"""Who made the request, as vouched for by the gateway.

The gateway verifies the caller's JWT and forwards the verified subject as
X-ICOP-User (and strips any client-supplied X-ICOP-* header first, see
services/gateway/app/routers/proxy.py). This service is only reachable
through the gateway on the internal network, so the header is trusted for
attribution. It is NOT used for authorization here -- the gateway's role
policy does that. A request that reaches this service without the header
(a direct internal call that bypassed the gateway) is recorded as such
rather than being attributed to a person.
"""

from fastapi import Header

UNATTRIBUTED = "unattributed-internal-call"


def caller_identity(x_icop_user: str | None = Header(default=None)) -> str:
    user = (x_icop_user or "").strip()
    # Bounded so a malformed header can't bloat the audit table.
    return user[:255] if user else UNATTRIBUTED
