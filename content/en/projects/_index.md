---
title: Projects
linkTitle: Projects
menu: { main: { weight: 30 } }
---

RiftOniX builds open-source tools for Kubernetes, CI/CD, and infrastructure automation. Browse the projects below or see all repositories at [RiftOniX on GitHub](https://github.com/riftonix).

## [Kelm](https://github.com/riftonix/kelm)

Kelm is a Kubernetes operator that cleans up temporary environments when their time to live (TTL) expires. It can group multiple namespaces so that a preview or test environment expires as a unit.

## [Daggerverse](https://github.com/riftonix/daggerverse)

Daggerverse provides reusable Dagger modules and workflows for building container images, packaging Helm charts, running OpenTofu, and building static sites.

## [Helmorph](https://github.com/riftonix/helmorph)

Helmorph converts Kubernetes manifests into `values.yaml` for a universal Helm chart. It renders the target chart with the generated values and checks that the resulting resources match the input.

## [Shared Helm Charts](https://github.com/riftonix/helm-shared)

Reusable Helm charts for deploying Kubernetes workloads. The library charts support `appchart`, a chart for deploying different types of application components.

## [Shared Terraform Modules](https://github.com/riftonix/terraform-shared)

Reusable Terraform modules for infrastructure automation. Each module is maintained independently so projects can adopt only the modules they need.

## [Container Images](https://github.com/riftonix/container-images)

Base OCI container images built from Dockerfiles and Docker Buildx Bake definitions. Dagger workflows verify and publish the images.

## [Kafgres](https://github.com/riftonix/kafgres)

A small Go service that reads from PostgreSQL and publishes to Kafka. It provides a practical troubleshooting exercise covering configuration, connectivity, and health checks.

## [Metromaly](https://github.com/riftonix/metromaly)

A turn-based strategy game set in the Moscow Metro. Capture and develop stations, manage resources, and assemble squads to expand your territory.

## [RiftOniX Website](https://github.com/riftonix/riftonix.github.io)

Source code for `riftonix.io`, including the site content, project documentation, and engineering blog.
