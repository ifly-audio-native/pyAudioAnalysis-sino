# Test scripts and classifier training

Modified from upstream to use portable dataset paths and separate the bundled and external cases.

Install the checkout and pytest as described in the [project README](../README.md). Start in the repository root. The shell scripts use relative paths and run in `tests/`. Use a disposable working copy for integration runs because the scripts create files, including trained models and audio clips.

## Bundled tests

```bash
export MPLBACKEND=Agg
(cd pytests && python -m pytest -q)
(
  set -e
  cd tests
  for n in 00 01 04 05 07 08; do
    bash -e "cmd_test_$n.sh" ..
  done
)
```

The local classification script (`cmd_test_07.sh`) expects `models/svm_rbf_sm` at the root of the supplied directory. In a disposable checkout, link `models` to `pyAudioAnalysis/data/models` before running the scripts if that path is missing.

The six scripts cover spectrograms, chromagrams, HMM training and segmentation, silence removal and classification, and speaker diarization. Check both exit codes and logs for errors.

## External integration tests

Follow the [dataset instructions](../README.md#外部测试数据集) to set `PYAUDIOANALYSIS_DATA_ROOT` to an absolute path. Use a writable copy. Some scripts generate files in the dataset directory. Run the following in Bash.

```bash
export MPLBACKEND=Agg
(
  set -e
  cd tests
  for n in 02 02_B 02_C 03 06 09 10 11 12_{1..6}; do
    bash -e "cmd_test_$n.sh" "$PYAUDIOANALYSIS_DATA_ROOT"
  done
  python script_tests.py
)
```

This runs 14 shell scripts and one Python script. Keep those results separate from the four unit tests and six local scripts.

## Train classifiers

Run these optional commands from `tests/`. Both classifier scripts accept `-d` or read `PYAUDIOANALYSIS_DATA_ROOT` from the environment. An explicit `-d` takes precedence. Keep generated models separate from the bundled fixtures.

```bash
for classifier in svm_rbf knn; do
  for task in sm movie8 speakers speaker-gender music-genre6 4class; do
    python script_train_classifiers_all.py -d "$PYAUDIOANALYSIS_DATA_ROOT" \
      -c "$classifier" -t "$task"
  done
done
```
