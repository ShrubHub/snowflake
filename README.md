# `snowflake`

A Python package for understanding the uniqueness of folders. Determine if two folders contain exactly the same data or not using mulitple levels of uniqueness test.

## `folder`

A single folder object. Inspect # of files, # of bytes, filelists, and generate checksum hashes. Check the uniqueness of files within a single folder

## `comparison`

A comparison of two folders. Confirm that existing files are unique and that all files are present in both folders.

## Levels of comparison

* # of files
* # of bytes
* filelist
* checksums
* modification times

## Dev Notes

Environment setup

```
poetry install --with dev
```

Testing

```
poetry run pytest
```

Feature list
- don't make filepaths list initially

### Timing

- 1,680 GB folder comparison (3,360GB total processed) ran in 100 minuutes
- 200 GB folder comparision (400GB total processed) ran in 13 minutes
- 1,920 GB folder comparison (3,840GB total processed) of 33316 files ran in 67 minutes
