from unittest.mock import MagicMock, patch

import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime
from pathlib import Path

from snowflake.folder import Folder

def test_path_attribute(tmp_path):
    """Test that the Folder instance correctly stores the path attribute."""
    folder = Folder(tmp_path)
    assert folder.path == Path(tmp_path).resolve()

def test_path_attribute(tmp_path):
    """Test that the Folder instance correctly stores the path attribute from a string."""
    folder = Folder(str(tmp_path))
    assert folder.path == Path(tmp_path).resolve()

def test_nonexistent_path_raises_error():
    """Test that instantiating Folder with a nonexistent path raises an error."""
    nonexistent_path = '/this/path/does/not/exist'
    with pytest.raises(FileNotFoundError):
        Folder(nonexistent_path)

def test_file_path_raises_error(temp_file):
    """Test that instantiating Folder with a file path raises an error."""
    with pytest.raises(TypeError):
        Folder(temp_file)

def test_folder_files_list(temp_dir_full):
    """Test that the Folder instance correctly lists all files in the directory."""

    folder = Folder(temp_dir_full)
    expected_files = set([(temp_dir_full / "file1.txt").resolve(), (temp_dir_full / "file2 with spaces.txt").resolve(), (temp_dir_full / "subfolder" / "file3.txt").resolve()])
    assert set(folder.files_absolute) == expected_files
    assert folder.num_files == 3

def test_folder_byte_count(tmp_path):
    """Test that the Folder instance correctly calculates the total byte count of all files."""
    # Create some files in the temporary directory
    file1 = tmp_path / "file1.txt"
    file2 = tmp_path / "file2.txt"
    content1 = "content1"
    content2 = "content2"
    file1.write_text(content1)
    file2.write_text(content2)

    folder = Folder(tmp_path)
    expected_byte_count = len(content1) + len(content2)
    assert folder.num_bytes == expected_byte_count

def test_checksum_computation(temp_dir_full):
    """Test that the Folder instance correctly computes checksums for all files."""

    folder = Folder(temp_dir_full)
    folder.compute_checksums(proceed=True)

    assert all(isinstance(checksum, str) for checksum in folder.checksums.values())
    assert len(folder.checksums) == folder.num_files
    assert list(folder.checksums.keys()) == folder.files_relative
    assert folder.checksums == {
        Path("file1.txt"): 'd0b425e00e15a0d36b9b361f02bab63563aed6cb4665083905386c55d5b679fa',
        Path("file2 with spaces.txt"): 'dab741b6289e7dccc1ed42330cae1accc2b755ce8079c2cd5d4b5366c9f769a6',
        Path("subfolder/file3.txt"): '3edb4af0a0f7c03b911f09f72820d409dd0c9d86d183cac8a35848a8fc30a756',
    }

def test_get_creation_times(temp_dir_full):
    """Test that the Folder instance correctly retrieves the creation time of the folder."""

    folder = Folder(temp_dir_full)
    creation_times = folder.get_creation_times()

    assert isinstance(creation_times, dict)
    assert all(isinstance(k, Path) for k in creation_times.keys())
    assert all(isinstance(v, str) for v in creation_times.values())

def test_get_creation_times_notime_error(temp_dir_full):
    """Test that the Folder instance errors if the creation time is not available."""

    folder = Folder(temp_dir_full)
    with patch.object(Folder, '_get_creation_time', return_value=None):
        with pytest.raises(ValueError):
            folder.get_creation_times()

def test_private_creation_time_not_supported(temp_file):
    """Test unsupported or nonexistent birthtime retrieval for the folder."""
    fake_stat = MagicMock()
    del fake_stat.st_birthtime
    del fake_stat.st_ctime

    with patch('pathlib.Path.stat', return_value=fake_stat):
        creation_time = Folder._get_creation_time(temp_file)

    assert creation_time is None

def test_private_creation_time_macos(temp_file):
    """Test MacOS birthtime retrieval for the folder."""
    fake_stat = MagicMock()
    fake_stat.st_birthtime = 1672531200.0

    with patch('pathlib.Path.stat', return_value=fake_stat):
        creation_time = Folder._get_creation_time(temp_file)

    assert isinstance(creation_time, datetime)
    assert creation_time == datetime.fromtimestamp(fake_stat.st_birthtime)

def test_private_creation_time_windows(temp_file):
    """Test Windows ctime retrieval for the folder when birthtime is not available."""
    fake_stat = MagicMock()
    del fake_stat.st_birthtime
    fake_stat.st_ctime = 1672531200.0

    with patch('pathlib.Path.stat', return_value=fake_stat):
        creation_time = Folder._get_creation_time(temp_file)

    assert isinstance(creation_time, datetime)
    assert creation_time == datetime.fromtimestamp(fake_stat.st_ctime)

def test_internal_uniqueness_with_duplicates(temp_dir_duplicates):
    """Test that the Folder instance correctly identifies the presence of duplicate files."""

    folder = Folder(temp_dir_duplicates)
    folder.compute_checksums(proceed=True)

    assert folder.check_internal_uniqueness() == False

def test_internal_uniqueness_no_duplicates(temp_dir_full):
    """Test that the Folder instance correctly identifies a duplicate-free folder."""
    
    folder = Folder(temp_dir_full)
    folder.compute_checksums(proceed=True)
    
    assert folder.check_internal_uniqueness() == True
