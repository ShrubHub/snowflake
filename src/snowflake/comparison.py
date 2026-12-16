from snowflake.folder import Folder
from pathlib import Path


class Comparison:
    def __init__(self, folder1: Folder | str | Path, folder2: Folder | str | Path):
        # Initialize folders as Folder instances if they are not already
        self.folder1 = folder1 if isinstance(folder1, Folder) else Folder(folder1)
        self.folder2 = folder2 if isinstance(folder2, Folder) else Folder(folder2)

        self.results = {
            'bytesize': None,
            'numfiles': None,
            'filelist': None,
            'checksums': None,
            'modification_times': None
        }

    def __str__(self) -> str:
        return f"Comparison between {self.folder1.path} and {self.folder2.path}"

    def __repr__(self) -> str:
        return f"Comparison(folder1={self.folder1!r}, folder2={self.folder2!r})"    

    def bytesize_comparison(self) -> bool:
        '''Compares the sizes of the two folders. Returns True if they are equal, False otherwise.'''
        result = self.folder1.num_bytes == self.folder2.num_bytes
        self.results['bytesize'] = result
        return result

    def numfiles_comparison(self) -> bool:
        '''Compares the number of files in the two folders. Returns True if they are equal, False otherwise.'''
        result = self.folder1.num_files == self.folder2.num_files
        self.results['numfiles'] = result
        return result

    def filelist_comparison(self) -> bool:
        '''Compares the list of files in the two folders. Returns True if they are equal, False otherwise.'''
        result = set(self.folder1.files_relative) == set(self.folder2.files_relative)
        self.results['filelist'] = result
        return result
    
    # checksums and file modification times
    def checksums_comparison(self, proceed=False) -> bool:
        '''Compares the checksums of the two folders. Returns True if they are equal, False otherwise.'''
        result = self.folder1.compute_checksums(proceed=proceed) == self.folder2.compute_checksums(proceed=proceed)
        self.results['checksums'] = result
        return result

    def modification_times_comparison(self) -> bool:
        '''Compares the modification times of the two folders. Returns True if they are equal, False otherwise.'''
        result = self.folder1.modification_times == self.folder2.modification_times
        self.results['modification_times'] = result
        return result

    def compare_all(self, proceed=False) -> dict[str, bool]:
        '''Compares all aspects of the two folders and returns a dictionary with the comparison results.'''
        bytesize_result = self.bytesize_comparison()
        print(f'Completed bytesize comparison: Same # bytes? {bytesize_result}. Folder 1: {self.folder1.num_bytes}, Folder 2: {self.folder2.num_bytes}')
        numfiles_result = self.numfiles_comparison()
        print(f'Completed numfiles comparison: Same # files? {numfiles_result}. Folder 1: {self.folder1.num_files}, Folder 2: {self.folder2.num_files}')
        filelist_result = self.filelist_comparison()
        if filelist_result is False or bytesize_result is False or numfiles_result is False:
            response = input(f'Mismatch detected. Bytesize: {bytesize_result}, Num files: {numfiles_result}, Filelist: {filelist_result}. Continue to checksums?')
            if response.lower() not in ['y', 'yes']:
                return {
                    "bytesize": bytesize_result,
                    "numfiles": numfiles_result,
                    "filelist": filelist_result,
                    "checksums": None,
                    "modification_times": None,
                }
        print(f'Completed filelist comparison: Same file list? {filelist_result}')
        checksums_result = self.checksums_comparison(proceed=proceed)
        print(f'Completed checksums comparison: Same checksums? {checksums_result}')
        modification_times_result = self.modification_times_comparison()
        return {
            "bytesize": bytesize_result,
            "numfiles": numfiles_result,
            "filelist": filelist_result,
            "checksums": checksums_result,
            "modification_times": modification_times_result,
        }

    def filelist_mismatches(self) -> dict[str, list[str]]:
        '''Returns a dictionary with lists of files that are present in one folder but not the other.'''
        folder1_files = set(self.folder1.files_relative)
        folder2_files = set(self.folder2.files_relative)
        mismatches = {
            'folder1_only': list(folder1_files - folder2_files),
            'folder2_only': list(folder2_files - folder1_files)
        }
        return mismatches
