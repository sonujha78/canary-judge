import subprocess

CONF = "config/nginx/split.conf"


def set_weight(pct, container="cjg-nginx"):
    if not container.startswith("cjg-"):
        raise PermissionError(f"refusing to touch non-demo container: {container}")
    if pct <= 0:
        body = "    * stable;\n"
    elif pct >= 100:
        body = "    * canary;\n"
    else:
        body = f"    {pct}% canary;\n    * stable;\n"
    with open(CONF, "w") as f:
        f.write('split_clients "${request_id}" $cjg_pool {\n' + body + "}\n")
    subprocess.run(["docker", "exec", container, "nginx", "-s", "reload"],
                   check=True, capture_output=True)
