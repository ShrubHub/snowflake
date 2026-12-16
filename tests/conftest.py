import pytest
from pathlib import Path

@pytest.fixture
def temp_file(tmp_path):
    """Creates a temporary file with simple content."""
    file_path = tmp_path / "test_file.txt"
    file_path.write_text("sample content")
    return Path(file_path)

@pytest.fixture
def temp_dir_full(tmp_path):
    """Creates a temporary directory with 3 files. One file has a space in the name,
    one file is in a subfolder"""
    # Create some files in the temporary directory
    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2 with spaces.txt"
    file3 = tmp_path / "subfolder" / "file3.txt"
    file1.write_text("content1")
    file2.write_text("content2")
    file3.parent.mkdir(exist_ok=True)
    file3.write_text("content3")

    return Path(tmp_path)

@pytest.fixture
def temp_dir_duplicates(tmp_path):
    """Creates a temporary directory with two folders containing duplicate files."""
    file1 = tmp_path / "folder1" / "file1.txt"
    file2 = tmp_path / "folder2" / "file2.txt"
    file1.parent.mkdir(exist_ok=True)
    file2.parent.mkdir(exist_ok=True)
    shared_content = "content1"
    file1.write_text(shared_content)
    file2.write_text(shared_content)

    return Path(tmp_path)
