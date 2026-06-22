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