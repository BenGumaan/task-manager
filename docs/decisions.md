# Architecture Decisions

## ADR-001

Date: 18-06-2026

Status: Accepted

### Decision

Use a Monorepo structure.

### Context

The project contains a frontend and backend that will evolve together while learning full-stack engineering concepts.

### Reason

- Frontend and backend evolve together.
- Better learning experience.

### Consequences

- Single repository.
- Shared documentation.
- Shared roadmap.
- Shared deployment workflows.
- Simpler CI/CD
- Simpler Docker setup
- Easier onboarding

## ADR-002

Date: 2026-06-19

Status: Accepted

### Decision

Use Git Flow-inspired branching:

- main
- develop
- feature/*

### Context

The project is a learning project intended to simulate professional software development workflows.

### Consequences

- main remains stable
- develop acts as integration branch
- all work starts from feature branches
- easier future CI/CD implementation

## ADR-003

### Decision

Use pnpm as the package manager for the frontend.

### Context

The project is organized as a monorepo and aims to use modern tooling while remaining easy to maintain.

### Consequences

- Faster dependency installation
- Shared package store across projects
- Better fit for monorepo development
- Team members will need pnpm installed

## ADR-004

### Decision

Use a simple type-based folder structure initially.

### Context

The application is small, and organizing by technical responsibility keeps navigation straightforward. As the codebase grows and features become more complex, the structure may evolve toward feature-based organization.

### Consequences

Easy to understand for new contributors.
Minimal upfront complexity.
Possible future refactor if features become large.

## ADR-005

### Decision

Restructure folders only when they have enough responsibility or complexity to justify separation.

### Context

The project is intentionally starting with a simple architecture to optimize readability and learning. As the application grows, folders may be reorganized to better reflect responsibilities.

### Consequences

Compact project structure.
Easy to understand for new contributors.
Possible future refactor if features become large.
Avoid premature abstraction.