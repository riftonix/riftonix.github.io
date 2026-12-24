# Infrastructure Rules

## Contents

1. [Kubernetes Operations Safety](#1-kubernetes-operations-safety)
2. [Prefer OpenTofu](#2-prefer-opentofu)

## 1. Kubernetes Operations Safety

These rules apply to all `kubectl` and Kubernetes MCP interactions, in local, staging, and production clusters.

- You may run read-only inspection and diagnostic commands by default (such as `kubectl get`, `kubectl describe`, `kubectl logs`, and `kubectl get events`) when needed to understand or troubleshoot a request, subject to the context and namespace rules below. Deployments and any mutations to cluster resources require an explicit request for the exact operation per [Do Not Run External or Heavy Operations](common.md#4-do-not-run-external-or-heavy-operations).
- Before the first Kubernetes command or tool call in a task and before every mutation, run `kubectl config current-context` or the equivalent context tool and state the result to the user. Never switch context implicitly; get explicit approval for every context switch.
- Specify the namespace explicitly for every namespaced resource. Never rely on the current context's default namespace. Ask for a namespace if the user did not specify one. Do not pass a namespace for cluster-scoped resources, such as nodes, namespaces, CRDs, ClusterRoles, and PersistentVolumes. Use `--all-namespaces` (`-A`) only for read-only commands.
- Read a resource with `kubectl get`, `kubectl describe`, or an equivalent tool before modifying it. Prefer `kubectl diff -f <file>` or `kubectl apply --dry-run=server -f <file>` before apply. Show non-trivial diffs. Read and review generated manifests in full and get user confirmation before applying to production.
- Never run `kubectl delete` without explicit user intent. Never use `--force`, `--grace-period=0`, `--cascade=force`, or forced eviction without approval of that exact flag for that exact operation.
- Never automatically create, modify, read, or rotate Secrets. Each Secret operation requires explicit user instruction.
- After mutating a workload, such as a Deployment, StatefulSet, or DaemonSet, inspect `kubectl rollout status <resource>` or equivalent and do not report success until it is confirmed. After mutating other resources, confirm the result with `kubectl get` or `kubectl describe`. On failure, inspect events, resource details, and logs before any further mutation.

## 2. Prefer OpenTofu

Use OpenTofu and the `tofu` command instead of Terraform and the `terraform` command whenever the project, provider, module, state, or user request supports both tools. Preserve `terraform` only when it is explicitly required by the project, an external interface, a compatibility constraint, or the user. Do not rename Terraform-specific configuration, provider addresses, state files, or documentation identifiers solely because `tofu` is preferred.

Do not run `tofu plan`, `tofu apply`, `terraform plan`, `terraform apply`, or operations that change cloud resources unless the user explicitly requests the exact operation, per [Do Not Run External or Heavy Operations](common.md#4-do-not-run-external-or-heavy-operations).
