import os
import hashlib
from pathlib import Path
from datetime import datetime
from collections import defaultdict

class Folder:
    def __init__(self, path: str | Path, omit_path: str = None):
        # Check and initialize the folder path
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f'Provided path {path} does not exist')
        elif not path.is_dir():
            raise TypeError(f'Provided path {path} is not a directory')
        self.path = path.resolve()  # self.path.name gives last dir
        self.omit_path = omit_path

        # Extract filepath attributes, checking for symlinks
        self.files_absolute = [f for f in self.path.glob('**') if f.is_file() and (self.omit_path is None or self.omit_path not in str(f))]
        self.files_relative = [f.relative_to(self.path) for f in self.files_absolute]
        self._check_symlinks()
        self.num_files = len(self.files_absolute)

        # Generate byte count
        self.num_bytes = sum(f.stat().st_size for f in self.files_absolute)

        # Initialize empty file contents dictionary
        self._file_contents = None
        self._has_creation_times = False
        self._has_modification_times = False
        self._has_checksums = False
        

    @property
    def checksums(self) -> dict[Path, str]:
        if self._file_contents is None or not self._has_checksums:
            self.compute_checksums()
        return {f: v['checksum'] for f, v in self._file_contents.items() if 'checksum' in v}

    @property
    def creation_times(self) -> dict[Path, str]:
        if self._file_contents is None or not self._has_creation_times:
            self.get_creation_times()
        return {f: v['creation_time'] for f, v in self._file_contents.items() if 'creation_time' in v}

    @property
    def modification_times(self) -> dict[Path, str]:
        if self._file_contents is None or not self._has_modification_times:
            self.get_modification_times()
        return {f: v['modification_time'] for f, v in self._file_contents.items() if 'modification_time' in v}

    def __repr__(self):
        return f"Folder(path={self.path}, num_bytes={round(self.num_bytes/1e6, 0)}MB, num_files={self.num_files})"

    def __str__(self):
        return f"Folder at {self.path} with {self.num_files} files and {round(self.num_bytes/1e6, 0)}MB bytes"

    def get_creation_times(self) -> dict[Path, str]:
        '''Retrieves the creation times for all files in the folder.
        Returns a dictionary mapping file paths to their creation times as strings.'''
        # Initialize the file_contents dict, if it doesn't exist
        if self._file_contents is None:
            self._file_contents = defaultdict(dict)

        # Populate the creation times for each file
        for filepath in self.files_relative:
            filepath_abs = self.path / filepath
            creation_time = self._get_creation_time(filepath_abs)
            if creation_time is not None:
                self._file_contents[filepath]['creation_time'] = creation_time.strftime("%Y-%m-%d %H:%M:%S")
            else:
                raise ValueError(f"Could not determine creation time for file: {filepath_abs}")

        self._has_creation_times = True
        return self.creation_times

    def get_modification_times(self) -> dict[Path, str]:
        '''Retrieves the modification times for all files in the folder.
        Returns a dictionary mapping file paths to their modification times as strings.'''
        # Initialize the file_contents dict, if it doesn't exist
        if self._file_contents is None:
            self._file_contents = defaultdict(dict)

        # Populate the modification times for each file
        for filepath in self.files_relative:
            filepath_abs = self.path / filepath
            modification_time = filepath_abs.stat().st_mtime
            if modification_time is not None:
                self._file_contents[filepath]['modification_time'] = datetime.fromtimestamp(modification_time).strftime("%Y-%m-%d %H:%M:%S")
            else:
                raise ValueError(f"Could not determine modification time for file: {filepath_abs}")

        self._has_modification_times = True
        return self.modification_times

    def compute_checksums(self, proceed=False) -> dict[Path, str]:
        '''Computes and returns the SHA-256 checksums for all files in the folder.
        Updates the instance's checksums dictionary.
        :proceed: Whether to proceed with checksum computation without user confirmation.'''

        # Confirm checksum creation with user, if not explicitly instructed
        if not proceed:
            answer = input(f"Do you want to compute checksums for {self.num_files} files of {self.num_bytes/1e6}MB? (yes/no): ").strip().lower()
            if answer not in ("yes", "y"):
                # TODO still want to be able to return without erroring. but when run as part of
                # checksum run all this returns True somehow
                return None
                # raise ValueError("Checksum computation aborted by user")
        
        # Initialize the file_contents dict, if it doesn't exist
        if self._file_contents is None:
            self._file_contents = defaultdict(dict)
            
        # Compute checksums for all files
        for filepath in self.files_relative:
            filepath_abs = self.path / filepath
            with open(filepath_abs, "rb") as f:
                digest_obj = hashlib.file_digest(f, "sha256")
            self._file_contents[filepath]['checksum'] = digest_obj.hexdigest()

        self._has_checksums = True
        return self.checksums

    def check_internal_uniqueness(self) -> bool:
        '''Checks if all files in the folder have unique contents'''
        if not self.checksums:
            raise ValueError("Checksums have not been computed yet")

        return len(set(self.checksums.values())) == len(self.files_absolute)

    @staticmethod
    def _get_creation_time(path: Path) -> float | None:
        stat = path.stat()
        creation_time = None

        # Try macOS/BSD birthtime
        if hasattr(stat, 'st_birthtime'):
            creation_time = datetime.fromtimestamp(stat.st_birthtime)
        # Try Windows ctime if birthtime not available
        elif hasattr(stat, 'st_ctime'):
            creation_time = datetime.fromtimestamp(stat.st_ctime)

        return creation_time

    def _check_symlinks(self):
        """Checks if there are any symlinks in the folder."""
        for f in self.files_absolute:
            if f.is_symlink():
                raise ValueError(f'Found symlink: {f}')
