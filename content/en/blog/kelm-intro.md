---
title: "Automatically Cleaning Up Kubernetes Preview Environments with Kelm"
date: 2026-12-01T12:00:00+03:00
categories: [Kubernetes]
tags: [kubernetes, kelm, operator, helm, ttl]
images:
  - https://i.postimg.cc/RVTWS1GG/2026-12-01-kelm-intro.png
description: "How Kelm, a Kubernetes operator, cleans up groups of namespaces when their time to live (TTL) expires."
author: rift0nix
---

![Kelm article cover](https://i.postimg.cc/RVTWS1GG/2026-12-01-kelm-intro.png)

When several developers test different features in a shared environment, one developer can deploy their branch while another is still testing. A temporary environment for each branch or pull request lets developers test independently, with a dedicated application, database, and frontend if needed. A handful of environments are easy to clean up by hand. As the team works on more features in parallel, it's easier to forget about environments that are no longer needed. They keep consuming cluster resources, and over time it gets harder to remember why each one was created or whether it's safe to delete.

Kubernetes doesn't have a built-in mechanism for deleting namespaces after a set amount of time. One way to automate cleanup is with a scheduled pipeline in a CI system like GitLab. The pipeline connects to the clusters and deletes expired namespaces. That sounds straightforward, but there are a few complications:

1. The pipeline needs credentials to connect to each cluster. Passing those credentials to CI may be something your security team won't approve.
2. One environment can span several namespaces. You need custom logic to identify which namespaces belong together, track the lifetime of the environment, and delete it as a group.
3. Cleanup is harder to maintain across multiple clusters. You need to keep track of the clusters and their access settings, as well as which cleanups succeeded and which need to be retried. If one cluster is unreachable, cleanup should still continue in the others.
4. Cleanup doesn't always end with `kubectl delete`. Kubernetes first removes the resources inside the namespace. If a resource is waiting for a finalizer to be removed, the namespace can stay in `Terminating` for a long time. The pipeline has to verify that the namespace is gone and report if cleanup gets stuck.

Instead of building that logic for every pipeline, you can use [Kelm](https://github.com/riftonix/kelm), a Kubernetes operator from [RiftOniX](https://github.com/riftonix). It watches namespaces, calculates the lifetime of each environment as a group, and deletes the group when its time to live (TTL) expires.

## How Kelm Works

CI still deploys the environment. At deploy time, it marks which namespaces belong to the environment and specifies how long it should live. Kelm takes over from there, so CI no longer needs a scheduled pipeline that visits each cluster to delete old namespaces. In a multi-cluster setup, each cluster runs its own Kelm instance to manage local environments.

Suppose the application and database run in separate namespaces. To make Kelm treat them as one environment, add the `kelm.riftonix.io/managed: "true"` label to both namespaces and give them the same `kelm.riftonix.io/env.name` label value. Here's what the application namespace manifest might look like:

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: feature-check-api
  labels:
    kelm.riftonix.io/managed: "true"
    kelm.riftonix.io/env.name: "feature-check"
  annotations:
    kelm.riftonix.io/ttl.removal: "8h"
    kelm.riftonix.io/ttl.refreshed-at: "2026-12-01T09:15:00Z"
```

Set both labels on the database namespace too so it joins the same environment. Only `kelm.riftonix.io/managed: "true"` is required: without `kelm.riftonix.io/env.name`, Kelm tracks a namespace as a standalone environment, and if you omit the TTL annotations it falls back to the default TTL (`24h`, configurable via `DEFAULT_REMOVAL_TTL`) counted from the namespace creation time. Annotation values can differ across namespaces in a group, though explicitly empty or malformed values are rejected; Kelm skips an invalid namespace while valid members of the same group can still expire.

The environment has a single deletion deadline. Kelm takes the largest `kelm.riftonix.io/ttl.removal` value in the group (using the default TTL for members that omit it) and adds it to the latest timestamp across all namespace creation timestamps and `kelm.riftonix.io/ttl.refreshed-at` values. That way, a namespace with a shorter TTL won't trigger early deletion of the environment. Use the actual deployment time in RFC 3339 format in place of the example timestamp. When CI deploys a new build, it can extend the lifetime of the whole group by writing the current time to `kelm.riftonix.io/ttl.refreshed-at` on one namespace.

Kelm uses the Kubernetes watch API to react to namespace changes and recalculate the deadline for the affected environment. It also periodically reconciles against the current cluster state, so it can recover the deadline if it misses an event. Once the deadline passes, Kelm deletes the group's namespaces one at a time. If a namespace doesn't disappear within the initial wait, Kelm tries clearing the namespace's finalizers and checks again. This can leave resources behind if Kubernetes couldn't finish cleaning them up. If deletion still fails, Kelm schedules a retry.

## Configure Custom Cleanup

Some resources may outlive their environment's namespaces. Kelm provides experimental [removal hooks](https://github.com/riftonix/kelm/blob/master/docs/explanation/removal-hooks.md) for those cases: at deploy time, CI can store cleanup commands in namespace annotations.

Take [Zarf](https://docs.zarf.dev/) as an example. It bundles manifests, charts, and images into packages you can deploy to Kubernetes without internet access. Zarf has its own commands for installing and removing packages and cleaning up its registry. If CI installed a Zarf package, it could record two cleanup steps in the annotations of one namespace in the environment:

```yaml
metadata:
  annotations:
    kelm.riftonix.io/hooks.pre: |
      - name: zarf-remove
        image: ghcr.io/zarf-dev/zarf/agent:v1.0.1
        command: ["/zarf"]
        args: ["package", "remove", "preview-app", "--confirm"]
    kelm.riftonix.io/hooks.post: |
      - name: zarf-prune
        image: ghcr.io/zarf-dev/zarf/agent:v1.0.1
        command: ["/zarf"]
        args: ["tools", "registry", "prune", "--confirm"]
```

When the TTL expires, Kelm runs `zarf-remove` from `hooks.pre` as a Kubernetes Job in the `kelm` namespace before it starts deleting the preview namespaces. Use the Zarf image version and package name that match your deployment. If you deployed the package with Zarf's `--namespace` override, pass the same override to `package remove`.

Once all target namespaces are gone, Kelm can run the optional `zarf-prune` Job from `hooks.post`. It removes images that deployed Zarf packages don't reference across the registry. Use it only where registry-wide pruning is appropriate and safe alongside other deployments and removals.

Each annotation can define several steps. A step has a name (`name`), an image (`image`), and a command (`command`). Arguments (`args`) are optional. Kelm runs the steps in order and passes commands through without variable substitution. A hook phase declared on one namespace applies to the entire environment. If several namespaces declare the same phase, their step lists must match; malformed or conflicting declarations block the group's cleanup.

Hooks are best effort. A failed or unconfirmed Job skips the remaining steps in that phase. Namespace deletion still proceeds if a pre-removal step fails, and a deletion retry can run the pre-removal steps again. Use commands that can safely run more than once. A controller restart or a resync after partial deletion can lose pending post-removal work, so keep a separate way to recover any required external cleanup.

## Try Kelm

For TTL-based namespace cleanup, install the latest stable [Kelm](https://github.com/riftonix/kelm/releases/latest) release from the published OCI Helm chart:

```sh
helm install kelm oci://ghcr.io/riftonix/charts/kelm \
  --namespace kelm --create-namespace
```

Hooks are disabled by default. If an environment has hook annotations and hooks are disabled, Kelm won't schedule its deletion. To try the Zarf example, first create a dedicated `zarf-cleanup` ServiceAccount in the `kelm` namespace and grant it the permissions the cleanup commands need. Then enable hooks on the Helm release:

```sh
helm upgrade --install kelm oci://ghcr.io/riftonix/charts/kelm \
  --namespace kelm \
  --set generic.hooksRbac.enabled=true \
  --set-string deployments.controller.containers.kelm.env.HOOKS_ENABLED=true \
  --set-string deployments.controller.containers.kelm.env.HOOKS_SERVICE_ACCOUNT_NAME=zarf-cleanup
```

With `generic.hooksRbac.enabled=true`, the chart grants the controller `create` and `get` permissions for Jobs in `kelm`. The cleanup commands run with the dedicated ServiceAccount's permissions. Because hook annotations specify which image and command to run, use RBAC and admission policies to restrict the creation of managed namespaces and the ability to write hook annotations to trusted deployment accounts. See the [Helm chart reference](https://github.com/riftonix/kelm/blob/master/docs/reference/helm-values.md) for Job retry and deadline settings. If you're upgrading from 0.2.x, check the [migration guide](https://github.com/riftonix/kelm/blob/master/docs/how-to/deploy-with-helm.md#migrate-from-02x-to-030): chart values and resource names changed in 0.3.0.

## See Why an Environment Is Blocked

The chart configures `/healthz` and `/readyz` probes and exposes Prometheus metrics. The `kelm_blocked_environment_info` metric identifies the affected environment, namespace, and reason. The bundled Grafana dashboard puts blocked environments and invalid namespaces at the top of its Live Environments table, so you can spot cases such as invalid TTL annotations or hooks that haven't been enabled. See the [metrics and dashboard guide](https://github.com/riftonix/kelm/blob/master/docs/reference/metrics.md) to set up scraping and import the dashboard.

## Conclusion

With Kelm, your team can deploy an isolated environment for each feature without maintaining a separate pipeline to clean up unused environments. CI defines which namespaces belong to the environment and how long it should live. The operator in each cluster tracks that deadline and starts cleanup when it expires. If the environment has resources outside its namespaces, CI can record best-effort cleanup commands at deploy time.

If Kelm doesn't cover your use case yet, [open an issue](https://github.com/riftonix/kelm/issues) and tell us how your environments are set up and what you still clean up by hand. We'd like to understand your use case and fill in the gaps. If you already have a solution, [pull requests](https://github.com/riftonix/kelm/pulls) are welcome.
