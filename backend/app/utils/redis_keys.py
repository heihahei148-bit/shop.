def login_limit_key(username: str, client_ip: str) -> str:
    return f"login_limit:{client_ip}:{username}"


def token_blacklist_key(jti: str) -> str:
    return f"token_blacklist:{jti}"
