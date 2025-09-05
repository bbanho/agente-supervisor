# tools.py
import subprocess
from datetime import datetime

# --- Ferramentas BTRFS ---
# Assumindo que /path/to/project é um subvolume BTRFS

def create_snapshot(source_subvolume: str, snapshot_dir: str) -> str:
    """Cria um snapshot BTRFS read-only de um subvolume."""
    snapshot_name = f"snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    snapshot_path = f"{snapshot_dir}/{snapshot_name}"
    # CRÍTICO: O usuário 'agent_runner' precisa de permissão no sudoers para este comando específico.
    command = ["sudo", "btrfs", "subvolume", "snapshot", "-r", source_subvolume, snapshot_path]
    try:
        subprocess.run(command, check=True, capture_output=True, text=True)
        return f"Snapshot read-only criado com sucesso em: {snapshot_path}"
    except subprocess.CalledProcessError as e:
        return f"Erro ao criar snapshot: {e.stderr}"

def rollback_from_snapshot(working_subvolume: str, snapshot_path: str) -> str:
    """Restaura um subvolume a partir de um snapshot."""
    # CRÍTICO: Esta é uma operação destrutiva!
    commands = [
        ["sudo", "btrfs", "subvolume", "delete", working_subvolume],
        ["sudo", "btrfs", "subvolume", "snapshot", snapshot_path, working_subvolume]
    ]
    try:
        for cmd in commands:
            subprocess.run(cmd, check=True, capture_output=True, text=True)
        return f"Rollback para o snapshot {snapshot_path} concluído com sucesso."
    except subprocess.CalledProcessError as e:
        return f"Erro durante o rollback: {e.stderr}"

# --- Ferramentas Git ---

def commit_changes(work_dir: str, message: str) -> str:
    """Executa git add e commit no diretório de trabalho."""
    try:
        subprocess.run(["git", "add", "."], cwd=work_dir, check=True)
        subprocess.run(["git", "commit", "-m", message], cwd=work_dir, check=True)
        return "Alterações commitadas com sucesso."
    except subprocess.CalledProcessError as e:
        return f"Erro ao commitar: {e.stderr}"

def get_last_commit_diff(work_dir: str) -> str:
    """Retorna o diff do último commit."""
    try:
        result = subprocess.run(["git", "show", "HEAD"], cwd=work_dir, check=True, capture_output=True, text=True)
        return f"Diff do último commit:\n```diff\n{result.stdout}\n```"
    except subprocess.CalledProcessError as e:
        return f"Erro ao obter diff: {e.stderr}"
