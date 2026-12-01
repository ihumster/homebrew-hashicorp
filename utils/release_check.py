import os
import re

import hcl2
import requests
from jinja2 import Environment, FileSystemLoader

directory = "Formula"
owner = "hashicorp"

template_path = "utils/templates"
env = Environment(loader=FileSystemLoader(template_path), trim_blocks=True)
template = env.get_template("Formula.j2")

github_token = os.environ.get("GITHUB_TOKEN")
github_headers = {"Authorization": f"Bearer {github_token}"} if github_token else {}


def unquote(value):
    """Strip surrounding double quotes returned by python-hcl2 >= 4.x.

    Newer python-hcl2 keeps the literal quotes around string values (e.g.
    '"boundary"'), which breaks equality checks and template rendering. This
    recursively removes them from strings inside dicts and lists.
    """
    if isinstance(value, str) and len(value) >= 2 and value[0] == '"' and value[-1] == '"':
        return value[1:-1]
    if isinstance(value, list):
        return [unquote(item) for item in value]
    if isinstance(value, dict):
        return {key: unquote(item) for key, item in value.items()}
    return value


def load_hcl_config():
    url = "https://raw.githubusercontent.com/hashicorp/homebrew-tap/refs/heads/main/util/formula_templater/config.hcl"

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"Failed to fetch HashiCorp formula config from {url}: {exc}") from exc
    try:
        config = unquote(hcl2.loads(response.text))
    except Exception as exc:
        raise RuntimeError(f"Invalid HashiCorp formula config from {url}: {exc}") from exc
    if not isinstance(config, dict) or not isinstance(config.get("formula"), list) or not config["formula"]:
        raise RuntimeError(f"No formula entries in HashiCorp formula config from {url}")
    return config


def stable_version(value):
    """Parse a stable HashiCorp version as a numeric (major, minor, patch)."""
    match = re.fullmatch(r"v?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", value or "")
    return tuple(map(int, match.groups())) if match else None


def get_latest_release(repo, owner=owner):
    # GitHub's Latest marker can move to an older maintenance branch.
    url = f"https://api.github.com/repos/{owner}/{repo}/releases"
    newest = None
    page = 1
    while True:
        try:
            response = requests.get(
                url, params={"per_page": 100, "page": page},
                headers=github_headers, timeout=30,
            )
            response.raise_for_status()
            releases = response.json()
        except (requests.RequestException, ValueError) as exc:
            print(f"[WARN] Could not list releases for '{repo}' (page {page}): {exc}")
            return None
        if not isinstance(releases, list):
            print(f"[WARN] Unexpected release response for '{repo}' (page {page})")
            return None
        for release in releases:
            if release.get("draft") or release.get("prerelease"):
                continue
            version = stable_version(release.get("tag_name"))
            if version is not None and (newest is None or version > newest):
                newest = version
        if "next" not in response.links:
            break
        page += 1
    return ".".join(map(str, newest)) if newest is not None else None


def get_product_sha256(product, version):
    if product and version:
        url = f"https://hashicorp-releases.yandexcloud.net/{product}/{version}/{product}_{version}_SHA256SUMS"

        response = requests.get(url)
        ret_dict = {}
        if response.status_code == 200:
            for line in response.iter_lines():
                sum, file = line.decode("utf-8").split("  ")
                if "darwin_amd64." in file:
                    ret_dict.update({"darwin_amd64_sha": sum})
                elif "darwin_arm64." in file:
                    ret_dict.update({"darwin_arm64_sha": sum})
                elif "linux_amd64." in file:
                    ret_dict.update({"linux_amd64_sha": sum})
                elif "linux_arm." in file:
                    ret_dict.update({"linux_arm_sha": sum})
                elif "linux_arm64." in file:
                    ret_dict.update({"linux_arm64_sha": sum})

        return ret_dict
    return None


def get_hcl_config(product, config):
    for conf in config["formula"]:
        if conf["product"] == product:
            return conf


def main():
    config = load_hcl_config()

    if config:
        products = []
        for filename in os.listdir(directory):
            if filename.endswith(".rb"):
                file_path = os.path.join(directory, filename)

                with open(file_path, "r", encoding="utf-8") as file:
                    content = file.readlines()

                version_value = None

                for line in content:
                    match = re.match(r'^\s*version\s*"(.*)"\s*$', line)
                    if match:
                        version_value = match.group(1)
                        break
                name = filename[:-3]
                products.append(
                    {
                        "name": name,
                        "version": version_value,
                        "file_path": file_path,
                    }
                )

        for product in products:
            latest_release_version = get_latest_release(product["name"])
            current = stable_version(product["version"])
            latest = stable_version(latest_release_version)
            if current is None or latest is None:
                print(f"[WARN] No comparable stable versions for '{product['name']}'")
                continue
            if latest < current:
                print(
                    f"[WARN] Skipping downgrade of '{product['name']}': "
                    f"{product['version']} -> {latest_release_version}"
                )
                continue
            if latest == current:
                continue
            productConfig = get_hcl_config(product["name"], config)
            if not productConfig:
                print(f"[WARN] No HCL config found for '{product['name']}'")
            productShaDict = get_product_sha256(
                product["name"], latest_release_version
            )
            if not productShaDict:
                print(
                    f"[WARN] No SHA256 found for '{product['name']}' v{latest_release_version}"
                )
            if productConfig and productShaDict:
                productConfig["architectures"][0].update(productShaDict)
                productConfig.update({"version": latest_release_version})
                rendered_content = template.render(productConfig)
                with open(product["file_path"], "w", encoding="utf-8") as out_file:
                    out_file.write(rendered_content)
            else:
                print(f"Error getting config or sha256 for '{product['name']}'")



if __name__ == "__main__":
    main()
