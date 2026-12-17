#!/usr/bin/python

"""Install a loopback proxy location for the shared public API virtual host."""

import re
import textwrap

from ansible.module_utils.basic import AnsibleModule
from ansible.module_utils.nginx_config import write_nginx_config

DOCUMENTATION = r"""
---
module: external_api
short_description: Expose a local service at a public API path
description:
  - Installs an nginx location for the shared API virtual host.
  - Strips the matched path prefix before proxying to a local port.
options:
  path:
    description: One lowercase URL segment with a leading slash.
    required: true
    type: str
  proxy_port:
    description: Loopback port the service listens on.
    required: true
    type: int
  exact:
    description: Match only the path itself.
    type: bool
    default: false
  extras:
    description: Additional nginx directives inside the location.
    type: str
    default: ""
"""

EXAMPLES = r"""
- name: Expose Meal Log
  external_api:
    path: /meal-log
    proxy_port: 9006
"""

CONFIG_DIR = "/etc/nginx/api-services.d"
PATH_PATTERN = re.compile(r"/([a-z0-9](?:[a-z0-9-]*[a-z0-9])?)")


def render_nginx_config(path, proxy_port, exact, extras):
    location = f"= {path}" if exact else f"~ ^{path}(?:/|$)"
    directives = [
        f"proxy_pass http://127.0.0.1:{proxy_port};",
        "proxy_set_header Host $host;",
        "proxy_set_header X-Forwarded-Proto $scheme;",
        "proxy_request_buffering off;",
        f"rewrite ^{path}(?:/(.*))?$ /$1 break;",
    ]
    directives.extend(textwrap.dedent(extras).strip().splitlines())
    block = textwrap.indent("\n".join(directives), "    ")
    return f"location {location} {{\n{block}\n}}\n"


def main():
    module = AnsibleModule(
        argument_spec=dict(
            path=dict(type="str", required=True),
            proxy_port=dict(type="int", required=True),
            exact=dict(type="bool", default=False),
            extras=dict(type="str", default=""),
        ),
        supports_check_mode=True,
    )
    path = module.params["path"]
    match = PATH_PATTERN.fullmatch(path)
    if not match:
        module.fail_json(
            msg="path must be a single lowercase DNS label with a leading slash"
        )

    proxy_port = module.params["proxy_port"]
    if not 1 <= proxy_port <= 65535:
        module.fail_json(msg="proxy_port must be between 1 and 65535")

    config = render_nginx_config(
        path, proxy_port, module.params["exact"], module.params["extras"]
    )
    module.exit_json(changed=write_nginx_config(module, CONFIG_DIR, match[1], config))


if __name__ == "__main__":
    main()
