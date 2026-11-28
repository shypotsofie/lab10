# Lab 10: BuildFlow DSL Implementation

Educational implementation of the BuildFlow DSL designed in Lab 9 (including the `include_dir` extension).

## Run

```bash
python buildflow.py examples/valid_library.bflow
python buildflow.py examples/valid_library.bflow --dump-tokens
python buildflow.py examples/valid_library.bflow --dump-ast
python buildflow.py examples/valid_library.bflow --emit-cmake out/CMakeLists.txt
python buildflow.py examples/valid_extension.bflow --emit-cmake out/CMakeLists_ext.txt
python -m unittest discover -s tests -v
```

The implementation uses only the Python standard library.
