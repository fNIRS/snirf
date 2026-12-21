import h5py
import numpy as np
import warnings

from pathlib import Path
from pydantic import MISSING
from snirfblueprint import read_snirf, SNIRFModel

VALID_SNIRF_ML_PATH = f"{Path(__file__).parent}/data/valid_ml.snirf"
VALID_SNIRF_MLS_PATH = f"{Path(__file__).parent}/data/valid_mls.snirf"


# GOOD ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
def test_valid_measurementlist(capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH, verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_valid_measurementlists(capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH, verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()

def test_valid_no_context():
    result = read_snirf(VALID_SNIRF_ML_PATH)
    rebuilt = SNIRFModel.model_validate(result.model_dump())
    assert rebuilt is not None
    assert len(rebuilt.nirs) == len(result.nirs)
    assert np.array_equal(
        rebuilt.nirs[0].probe.wavelengths, result.nirs[0].probe.wavelengths
    )


# FILE PATH ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
def test_invalid_extension(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.save(f"{tmp_path}test.nirs")
    result = read_snirf(f"{tmp_path}test.nirs", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "ERROR: Valid SNIRF files must end with .snirf" in out


# LEVEL 0 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
def test_invalid_type(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=UserWarning)
        result.formatVersion = 0.1
        result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "\nformatVersion.str\n  Input should be a valid string" in out
    assert "\nformatVersion.bytes\n  Input should be a valid bytes" in out


def test_missing_field(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    del result.nirs
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "\nnirs\n  Field required" in out


def test_warn_extra_field(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.extra = "extra"
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "Extra fields present in SNIRFModel" in out


# LEVEL -1 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
def test_valid_missing_optional_labels(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.sourceLabels = MISSING
    result.nirs[0].probe.detectorLabels = MISSING
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_mismatched_sourceindex_sourcelabels(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.sourceLabels = result.nirs[0].probe.sourceLabels[:-1]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field sourceIndex and sourceLabels should match" in out


def test_mismatched_sourceindex_sourcepos(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.sourcePos2D = result.nirs[0].probe.sourcePos2D[:-1]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field sourceIndex and sourcePos2D should match" in out


def test_mismatched_detectorindex_detectorlabels(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.detectorLabels = result.nirs[0].probe.detectorLabels[:-1]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field detectorIndex and detectorLabels should match" in out


def test_mismatched_detectorindex_detectorpos(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.detectorPos2D = result.nirs[0].probe.detectorPos2D[:-1]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field detectorIndex and detectorPos2D should match" in out


def test_mismatched_wavelengthindex_wavelengthlabels(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.wavelengths = result.nirs[0].probe.wavelengths[:-1]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field wavelengthIndex and wavelengths should match" in out


def test_valid_frequencies(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.frequencies = np.array([10.0, 20.0])
    result.nirs[0].data[0].measurementList[0].dataType = 101
    result.nirs[0].data[0].measurementList[0].dataTypeIndex = 2
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()


def test_valid_frequencies_mls(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    result.nirs[0].probe.frequencies = np.array([10.0, 20.0])
    result.nirs[0].data[0].measurementLists.dataType = np.array(
        [101] * result.nirs[0].data[0].measurementLists.dataType.shape[0]
    )
    result.nirs[0].data[0].measurementLists.dataTypeIndex = np.array(
        [1, 2] * (result.nirs[0].data[0].measurementLists.dataType.shape[0] // 2)
    )
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()


def test_missing_frequencies(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].measurementList[0].dataType = 101
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field frequencies is required for dataType 101-200" in out


def test_missing_frequencies_mls(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    result.nirs[0].data[0].measurementLists.dataType = np.array(
        [101] * result.nirs[0].data[0].measurementLists.dataType.shape[0]
    )
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field frequencies is required for dataType 101-200" in out


def test_missing_wavelengthsemission_fluorescence(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].measurementList[0].dataType = 51
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field wavelengthsEmission is required for fluorescence dataType" in out


def test_missing_wavelengthsemission_fluorescence_mls(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    result.nirs[0].data[0].measurementLists.dataType = np.array(
        [51] * result.nirs[0].data[0].measurementLists.dataType.shape[0]
    )
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field wavelengthsEmission is required for fluorescence dataType" in out


def test_valid_wavelengthsemission_fluorescence(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].measurementList[0].dataType = 51
    result.nirs[0].probe.wavelengthsEmission = np.array([690.0, 830.0])
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_valid_wavelengthsemission_fluorescence_mls(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    result.nirs[0].data[0].measurementLists.dataType = np.array(
        [51] * result.nirs[0].data[0].measurementLists.dataType.shape[0]
    )
    result.nirs[0].probe.wavelengthsEmission = np.array([690.0, 830.0])
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_missing_timedelaywidths(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.timeDelays = np.array([0.1])
    result.nirs[0].data[0].measurementList[0].dataType = 201
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field timeDelayWidths is required for dataType 201-300" in out


def test_mismatched_datatypeindex_frequencies(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.frequencies = np.array([10.0])
    result.nirs[0].data[0].measurementList[0].dataType = 101
    result.nirs[0].data[0].measurementList[0].dataTypeIndex = 2
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field dataTypeIndex and frequencies should match" in out


# LEVEL -2 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
def test_valid_extra_field(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].metaDataTags.extra = "extra"
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_invalid_dim(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    result.nirs[0].data[0].dataTimeSeries = result.nirs[0].data[0].dataTimeSeries[
        :, :, None
    ]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "\nnirs.0.data.0.dataTimeSeries\n  Input should be a valid 2D array" in out


def test_valid_name(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].name = 'test_data'
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_invalid_name(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=UserWarning)
        result.nirs[0].data[0].name = 42
        result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "\nnirs.0.data.0.name.str\n  Input should be a valid string" in out
    assert "\nnirs.0.data.0.name.bytes\n  Input should be a valid bytes" in out


def test_measurementlist_measurementlists(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    mls = read_snirf(VALID_SNIRF_MLS_PATH).nirs[0].data[0].measurementLists
    result.nirs[0].data[0].measurementLists = mls
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "measurementList and measurementLists cannot both be present" in out


def test_missing_measurementlist_missing_measurementlists(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    del result.nirs[0].data[0].measurementList
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "One of measurementList or measurementLists" in out


def test_mismatched_datatimeseries_measurementlist(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].measurementList = result.nirs[0].data[0].measurementList[:-1]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field dataTimeSeries and measurementList should match" in out


def test_mismatched_datatimeseries_measurementlists(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    result.nirs[0].data[0].dataTimeSeries = result.nirs[0].data[0].dataTimeSeries[
        :, :-1
    ]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field dataTimeSeries and measurementLists should match" in out


def test_empty_measurementlists(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    for name in type(result.nirs[0].data[0].measurementLists).model_fields:
        value = getattr(result.nirs[0].data[0].measurementLists, name)
        if isinstance(value, np.ndarray):
            setattr(
                result.nirs[0].data[0].measurementLists,
                name,
                value[:0],
            )
    result.nirs[0].data[0].dataTimeSeries = (
        result.nirs[0].data[0].dataTimeSeries[:, :0]
    )
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Input should be a valid non-empty 1D array of integers" in out


def test_mismatched_datatimeseries_dataoffset(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    shape_datatimeseries = result.nirs[0].data[0].dataTimeSeries.shape
    result.nirs[0].data[0].dataOffset = np.zeros(shape_datatimeseries[1] - 1)
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field dataTimeSeries and dataOffset should match" in out


def test_mismatched_datatimeseries_time(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].time = result.nirs[0].data[0].time[:-1]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field dataTimeSeries and time should match" in out


def test_valid_datatimeseries_time_length_two(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    t = result.nirs[0].data[0].time
    result.nirs[0].data[0].time = np.array([t[0], t[1] - t[0]])  # [start, spacing]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()


def test_invalid_data(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].stim[0].data = result.nirs[0].stim[0].data[:, :2]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field data should have at least 3 columns" in out


def test_valid_datalabels(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].stim[0].dataLabels = np.array(
        [b'label'] * result.nirs[0].stim[0].data.shape[1],
        dtype=object
    )
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_mismatched_datalabels_data(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].stim[0].dataLabels = np.array(
        [b'label']*(result.nirs[0].stim[0].data.shape[1]-1),
        dtype=object
    )
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field dataLabels and data should match" in out


def test_invalid_group_type(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=UserWarning)
        result.nirs[0].probe = np.int64(5)
        result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Input should be a valid dictionary or instance of Probe" in out


def test_missing_source_positions(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    del result.nirs[0].probe.sourcePos2D
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "At least one of sourcePos2D or sourcePos3D is required" in out


def test_missing_detector_positions(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    del result.nirs[0].probe.detectorPos2D
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "At least one of detectorPos2D or detectorPos3D is required" in out


def test_valid_coordinatesystem(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.coordinateSystem = 'fsaverage'
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_warn_unrecognized_coordinatesystem(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.coordinateSystem = 'unrecognized'
    result.nirs[0].probe.coordinateSystemDescription = 'unrecognized'
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "Value of coordinateSystem is not recognized" in out
    assert "Field coordinateSystemDescription is required" not in out


def test_warn_missing_coordinatesystemdescription(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.coordinateSystem = 'unrecognized'
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "Value of coordinateSystem is not recognized" in out
    assert "Field coordinateSystemDescription is required" in out


def test_warn_fixed_length_scalar(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    path = f"{tmp_path}/test.snirf"
    result.save(path)
    with h5py.File(path, "r+") as f:
        f.create_dataset(
            "nirs1/probe/coordinateSystem",
            data=np.bytes_("fsaverage")
        )
    result = read_snirf(path, verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "fixed-length strings" in out


def test_warn_fixed_length_array(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    path = f"{tmp_path}/test.snirf"
    result.save(path)
    with h5py.File(path, "r+") as f:
        del f["nirs1/probe/detectorLabels"]
        f.create_dataset(
            "nirs1/probe/detectorLabels",
            data=np.array([b"D1", b"D2", b"D3", b"D4"], dtype="|S2")
        )
    result = read_snirf(path, verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "fixed-length strings" in out


def test_invalid_sourcepos2d_width(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.sourcePos2D = result.nirs[0].probe.sourcePos2D[:, :1]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field sourcePos2D should have 2 columns" in out


def test_invalid_detectorpos3d_width(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.detectorPos3D = np.zeros((1, 2))
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field detectorPos3D should have 3 columns" in out


def test_invalid_landmarkpos2d_width(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.landmarkPos2D = np.zeros((1, 1))
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field landmarkPos2D should have at least 2 columns" in out


def test_valid_landmarkpos2d_width(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.landmarkPos2D = np.zeros((1, 3))
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_invalid_landmarkpos3d_width(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.landmarkPos3D = np.zeros((1, 2))
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field landmarkPos3D should have at least 3 columns" in out


def test_valid_landmarkpos3d_width(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].probe.landmarkPos3D = np.zeros((1, 3))
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_mismatched_aux_time(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].aux[0].time = result.nirs[0].aux[0].time[:-1]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field dataTimeSeries and time should match" in out


def test_valid_aux_time_length_two(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    t = result.nirs[0].aux[0].time
    result.nirs[0].aux[0].time = np.array([t[0], t[1] - t[0]])  # [start, spacing]
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()


# LEVEL -3 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
def test_warn_zero_ml_index(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].measurementList[0].sourceIndex = 0
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "An index of zero in sourceIndex is usually undefined" in out


def test_invalid_ml_index(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].measurementList[0].sourceIndex = -1
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Input should be a valid integer greater than or equal to 0" in out


def test_invalid_ml_wavelengthactual_int(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].measurementList[0].wavelengthActual = 690
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Input should be a valid float" in out


def test_valid_ml_datatypelabel(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].measurementList[0].dataTypeLabel = 'dOD'
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_warn_unrecognized_ml_datatypelabel(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].measurementList[0].dataTypeLabel = 'unrecognized'
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "Value of dataTypeLabel is not recognized" in out


def test_warn_unrecognized_ml_datatype(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].measurementList[0].dataType = 42
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "Value of dataType is not recognized" in out


def test_missing_ml_datatype(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    result.nirs[0].data[0].measurementList[0].dataType = 99999
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field dataTypeLabel is required when dataType is 99999" in out


def test_warn_non_int32_scalar(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    path = f"{tmp_path}/test.snirf"
    result.save(path)
    with h5py.File(path, "r+") as f:
        del f["nirs1/data1/measurementList1/dataType"]
        f.create_dataset(
            "nirs1/data1/measurementList1/dataType",
            data=np.int64(result.nirs[0].data[0].measurementList[0].dataType)
        )
    result = read_snirf(path, verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "32-bit integers are recommended" in out


def test_warn_non_int32_array(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    path = f"{tmp_path}/test.snirf"
    result.save(path)
    with h5py.File(path, "r+") as f:
        del f["nirs1/data1/measurementLists/sourceIndex"]
        f.create_dataset(
            "nirs1/data1/measurementLists/sourceIndex",
            data=result.nirs[0].data[0].measurementLists.sourceIndex.astype(np.int64)
        )
    result = read_snirf(path, verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "32-bit integers are recommended" in out


def test_valid_uint32(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_ML_PATH)
    path = f"{tmp_path}/test.snirf"
    result.save(path)
    with h5py.File(path, "r+") as f:
        del f["nirs1/data1/measurementList1/dataType"]
        f.create_dataset(
            "nirs1/data1/measurementList1/dataType",
            data=np.uint32(result.nirs[0].data[0].measurementList[0].dataType)
        )
    result = read_snirf(path, verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_warn_zero_mls_index(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    result.nirs[0].data[0].measurementLists.sourceIndex[0] = 0
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "An index of zero in sourceIndex is usually undefined" in out


def test_invalid_mls_index(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    result.nirs[0].data[0].measurementLists.sourceIndex[0] = -1
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert (
        "should be a valid non-empty 1D array of integers greater than or equal to 0"
        in out
    )


def test_valid_mls_datatypelabel(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    result.nirs[0].data[0].measurementLists.dataTypeLabel = np.array(
        [b'dOD'] * result.nirs[0].data[0].measurementLists.dataType.shape[0],
        dtype=object
    )
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "error" not in out.lower()
    assert "warning" not in out.lower()


def test_warn_unrecognized_mls_datatypelabel(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    result.nirs[0].data[0].measurementLists.dataTypeLabel = np.array(
        [b'unrecognized'] * result.nirs[0].data[0].measurementLists.dataType.shape[0],
        dtype=object
    )
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "Value of dataTypeLabel is not recognized" in out


def test_warn_unrecognized_mls_datatype(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    result.nirs[0].data[0].measurementLists.dataType = np.array(
        [42] * result.nirs[0].data[0].measurementLists.dataType.shape[0]
    )
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is not None and "Valid SNIRFModel" in out
    assert "warning" in out.lower()
    assert "Value of dataType is not recognized" in out


def test_missing_mls_datatype(tmp_path, capsys):
    result = read_snirf(VALID_SNIRF_MLS_PATH)
    result.nirs[0].data[0].measurementLists.dataType = np.array(
        [99999] * result.nirs[0].data[0].measurementLists.dataType.shape[0]
    )
    result.save(f"{tmp_path}test.snirf")
    result = read_snirf(f"{tmp_path}test.snirf", verbose=True)
    out = capsys.readouterr().out
    assert result is None and "Valid SNIRFModel" not in out
    assert "Field dataTypeLabel is required when dataType is 99999" in out
