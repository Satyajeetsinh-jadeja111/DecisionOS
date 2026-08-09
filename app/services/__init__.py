"""Service layer: business logic between routers and the store (ADR-0017, §16.2).

Services never import the HTTP layer; routers call services, services call the
``store`` repositories. Tenant context is opened here (or in api deps) via
``store.session.tenant_session`` and always derived from trusted inputs.
"""
