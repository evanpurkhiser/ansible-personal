import os
import tempfile


def write_nginx_config(module, directory, name, config):
    path = os.path.join(directory, "{}.conf".format(name))

    try:
        with open(path, encoding="utf-8") as config_file:
            if config_file.read() == config:
                return False
    except FileNotFoundError:
        pass

    if module.check_mode:
        return True

    os.makedirs(directory, mode=0o755, exist_ok=True)
    descriptor, temporary_path = tempfile.mkstemp(dir=directory)

    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as config_file:
            config_file.write(config)
        os.chmod(temporary_path, 0o644)
        os.replace(temporary_path, path)
    finally:
        if os.path.exists(temporary_path):
            os.unlink(temporary_path)

    return True
