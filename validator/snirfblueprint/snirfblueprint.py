from __future__ import annotations

import h5py
import numpy as np
import os
import re

from pydantic import (BaseModel, ConfigDict, AfterValidator, BeforeValidator,
                      MISSING, ValidationError, ValidationInfo, model_validator,
                      field_validator)
from pydantic_core import PydanticCustomError
from typing import Annotated, Any

os.environ['PYDANTIC_ERRORS_INCLUDE_URL'] = 'false'
GREEN = '\033[32m'
ORANGE = '\033[33m'
RED = '\033[31m'
RESET = '\033[0m'

RECOGNIZED_INDEXED_PREFIXES = [
    'nirs',
    'data',
    'stim',
    'aux',
    'measurementList'
]
RECOGNIZED_COORDINATE_SYSTEMS = [
    'ICBM452AirSpace',
    'ICBM452Warp5Space',
    'IXI549Space',
    'fsaverage',
    'fsaverageSym',
    'fsLR',
    'MNIColin27',
    'MNI152Lin',
    'MNI152NLin2009aSym',
    'MNI152NLin2009aAsym',
    'MNI152NLin2009bSym',
    'MNI152NLin2009bAsym',
    'MNI152NLin2009cSym',
    'MNI152NLin2009cAsym',
    'MNI152NLin6Sym',
    'MNI152NLin6ASym',
    'MNI305',
    'NIHPD',
    'OASIS30AntsOASISAnts',
    'OASIS30Atropos',
    'Talairach',
    'UNCInfant',
    'CapTrak',
]
RECOGNIZED_DATA_TYPES = [
    1,
    51,
    101,
    102,
    151,
    152,
    201,
    251,
    301,
    351,
    401,
    410,
    99999,
]
FLUORESCENCE_DATA_TYPES = [51, 151, 152, 251, 351]
RECOGNIZED_DATA_TYPE_LABELS = [
    'dOD',
    'dMean',
    'dVar',
    'dSkew',
    'mua',
    'musp',
    'HbO',
    'HbR',
    'HbT',
    'H2O',
    'Lipid',
    'StO2',
    'BFi',
    'HRF dOD',
    'HRF dMean',
    'HRF dVar',
    'HRF dSkew',
    'HRF HbO',
    'HRF HbR',
    'HRF HbT',
    'HRF BFi',
]


# ======================================================================================
# TYPE HELPERS
# ======================================================================================
def check_nnint(v: np.integer) -> np.integer:
    if not v >= 0:
        raise PydanticCustomError(
            "nnint_type",
            "Input should be a valid integer greater than or equal to 0"
        )
    return v


def check_nnint_1d(v: np.ndarray) -> np.ndarray:
    if not (
        v.ndim == 1
        and v.size > 0
        and np.issubdtype(v.dtype, np.integer)
        and np.all(v >= 0)
    ):
        raise PydanticCustomError(
            "nnint_1d_ndarray",
            "Input should be a valid non-empty 1D array of integers "
            "greater than or equal to 0"
        )
    return v


def check_float_1d(v: np.ndarray) -> np.ndarray:
    if not (
        v.ndim == 1
        and np.issubdtype(v.dtype, np.floating)
    ):
        raise PydanticCustomError(
            "float_1d_ndarray",
            "Input should be a valid 1D array of floats"
        )
    return v


def check_float_2d(v: np.ndarray) -> np.ndarray:
    if not (
        v.ndim == 2
        and np.issubdtype(v.dtype, np.floating)
    ):
        raise PydanticCustomError(
            "float_2d_ndarray",
            "Input should be a valid 2D array of floats"
        )
    return v


def check_string_1d(v: np.ndarray) -> np.ndarray:
    if not (
        v.ndim == 1
        and v.dtype == object
        and all(isinstance(x, (str, bytes)) for x in v.flat)
    ):
        raise PydanticCustomError(
            "string_1d_ndarray",
            "Input should be a valid 1D array of variable-length strings"
        )
    return v


def check_string_2d(v: np.ndarray) -> np.ndarray:
    if not (
        v.ndim == 2
        and v.dtype == object
        and all(isinstance(x, (str, bytes)) for x in v.flat)
    ):
        raise PydanticCustomError(
            "string_2d_ndarray",
            "Input should be a valid 2D array of variable-length strings"
        )
    return v


def reject_non_float(v: Any) -> Any:
    if isinstance(v, (bool, int, np.integer)):
        raise PydanticCustomError("float_type", "Input should be a valid float")
    return v


StrictFloat = Annotated[float | np.floating, BeforeValidator(reject_non_float)]
NonNegativeInt = Annotated[int | np.integer, AfterValidator(check_nnint)]
NonNegativeInt1D = Annotated[np.ndarray, AfterValidator(check_nnint_1d)]
Float1D = Annotated[np.ndarray, AfterValidator(check_float_1d)]
Float2D = Annotated[np.ndarray, AfterValidator(check_float_2d)]
String1D = Annotated[np.ndarray, AfterValidator(check_string_1d)]
String2D = Annotated[np.ndarray, AfterValidator(check_string_2d)]


# ======================================================================================
# HDF5 HELPERS
# ======================================================================================
def load_snirf_group(group, group_name, report=None):
    """
    Recursively loads a SNIRF HDF5 group into a Pydantic dictionary.
    """
    result = {}

    for name, item in group.items():
        if isinstance(item, h5py.Dataset):
            string_dtype = h5py.check_string_dtype(item.dtype)
            if string_dtype is not None and string_dtype.length is not None:
                if report is not None:
                    report.add_warning(
                        f"Dataset {name} uses fixed-length strings; "
                        "variable-length strings are recommended"
                    )
            if item.dtype.kind in "iu" and item.dtype.itemsize != 4:
                if report is not None:
                    report.add_warning(
                        f"Dataset {name} uses {item.dtype} integers; "
                        "32-bit integers are recommended"
                    )
            value = item[()]
            if isinstance(value, np.ndarray) and value.dtype.kind == "S":
                value = value.astype(object)  # normalize to variable-length
            result[name] = value
        elif isinstance(item, h5py.Group):
            result[name] = load_snirf_group(item, name, report=report)

    # Sort by keys
    result = dict(sorted(result.items()))

    # Group indexed groups with valid prefixes
    if not re.fullmatch(r"stim\d*", group_name):  # avoid grouping stim.data
        for valid_indexed_prefix in RECOGNIZED_INDEXED_PREFIXES:
            pattern = rf"^{re.escape(valid_indexed_prefix)}(\d+)?$"
            indexed_keys = sorted(
                (
                    k for k in result
                    if re.fullmatch(pattern, k) and isinstance(result[k], dict)
                ),
                key=lambda k: int(re.fullmatch(pattern, k).group(1) or 1),
            )
            if indexed_keys:
                indexed_items = [result[key] for key in indexed_keys]
                # Remove items with indexed names
                for key in indexed_keys:
                    del result[key]
                # Add new item with a list of indexed groups
                result[valid_indexed_prefix] = indexed_items

    return result


def create_snirf_group(group, data):
    """
    Recursively creates an SNIRF HDF5 group from a Pydantic dictionary.
    """
    for key, value in data.items():
        # Handle indexed prefixes
        if isinstance(value, list) and key in RECOGNIZED_INDEXED_PREFIXES:
            for idx, item in enumerate(value):
                subgroup = group.create_group(f"{key}{idx+1}")
                create_snirf_group(subgroup, item)
            continue

        if isinstance(value, dict):
            subgroup = group.create_group(key)
            create_snirf_group(subgroup, value)
        elif isinstance(value, (str, bytes, np.bytes_)):
            if isinstance(value, str):
                value = value.encode('utf-8')
            group.create_dataset(
                key, data=value, dtype=h5py.string_dtype(encoding='utf-8')
            )
        elif isinstance(value, np.ndarray) and value.dtype.kind in "iu":
            group.create_dataset(key, data=value.astype(np.int32))
        elif isinstance(value, (int, np.integer)) and not isinstance(value, bool):
            group.create_dataset(key, data=np.int32(value))
        else:
            group.create_dataset(key, data=value)


# ======================================================================================
# PYDANTIC HELPERS
# ======================================================================================
class ValidationInfoReport:
    def __init__(self):
        self.warnings: list[str] = []

    def add_warning(self, message: str) -> None:
        self.warnings.append(message)

    def print_warnings(self) -> None:
        if self.warnings:
            print(
                f"{ORANGE}{len(self.warnings)} validation",
                f"warning{'s' if len(self.warnings) > 1 else ''}",
                f"for SNIRFModel{RESET}"
            )
            for warning in self.warnings:
                print(f"{ORANGE}  {warning}{RESET}")


class BaseModelAllowExtra(BaseModel):
    model_config = ConfigDict(
        arbitrary_types_allowed=True, extra="allow", strict=True
    )


class BaseModelWarnExtra(BaseModelAllowExtra):
    @model_validator(mode="before")
    @classmethod
    def warn_extra_fields(cls, data: Any, info: ValidationInfo) -> Any:
        if not isinstance(data, dict):
            return data
        report = info.context.get("report") if info.context else None
        extra_fields = set(data) - set(cls.model_fields)
        if report is not None and extra_fields:
            report.add_warning(
                f"Extra fields present in {cls.__name__} ({', '.join(extra_fields)})"
            )
        return data


# ======================================================================================
# SNIRF SCHEMA
# ======================================================================================
# LEVEL 0 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
class SNIRFModel(BaseModelWarnExtra):
    formatVersion: str | bytes
    nirs: list[Nirs]  # indexed

    def save(self, file_path: str) -> None:
        """
        Save a SNIRFModel as HDF5.

        Parameters
        ----------
        file_path : str
            Path of the file to which the data is saved.
        """
        data = self.model_dump(exclude_unset=True)
        with h5py.File(file_path, 'w') as f:
            create_snirf_group(f, data)


# LEVEL -1 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
class Nirs(BaseModelWarnExtra):
    metaDataTags: MetaDataTags  # simple
    data: list[Data]  # indexed
    stim: list[Stim] | MISSING = MISSING  # indexed
    probe: Probe  # simple
    aux: list[Aux] | MISSING = MISSING  # indexed

    # sourceIndex matches sourceLabels
    @model_validator(mode='after')
    def match_sourceindex_sourcelabels(self) -> "Nirs":
        for dat in self.data:
            if dat.measurementLists is not MISSING:
                source_indices = dat.measurementLists.sourceIndex
            elif dat.measurementList is not MISSING:
                source_indices = [ml.sourceIndex for ml in dat.measurementList]
            if self.probe.sourceLabels is not MISSING:
                if np.max(source_indices) > self.probe.sourceLabels.shape[0]:
                    raise PydanticCustomError(
                        "conflicting",
                        "Field sourceIndex and sourceLabels should match"
                    )
        return self

    # sourceIndex matches sourcePos2D/sourcePos3D
    @model_validator(mode='after')
    def match_sourceindex_sourcepos(self) -> "Nirs":
        for dat in self.data:
            if dat.measurementLists is not MISSING:
                source_indices = dat.measurementLists.sourceIndex
            elif dat.measurementList is not MISSING:
                source_indices = [ml.sourceIndex for ml in dat.measurementList]
            if self.probe.sourcePos2D is not MISSING:
                if np.max(source_indices) > self.probe.sourcePos2D.shape[0]:
                    raise PydanticCustomError(
                        "conflicting",
                        "Field sourceIndex and sourcePos2D should match"
                    )
            if self.probe.sourcePos3D is not MISSING:
                if np.max(source_indices) > self.probe.sourcePos3D.shape[0]:
                    raise PydanticCustomError(
                        "conflicting",
                        "Field sourceIndex and sourcePos3D should match"
                    )
        return self

    # detectorIndex matches detectorLabels
    @model_validator(mode='after')
    def match_detectorindex_detectorlabels(self) -> "Nirs":
        for dat in self.data:
            if dat.measurementLists is not MISSING:
                detector_indices = dat.measurementLists.detectorIndex
            elif dat.measurementList is not MISSING:
                detector_indices = [ml.detectorIndex for ml in dat.measurementList]
            if self.probe.detectorLabels is not MISSING:
                if np.max(detector_indices) > self.probe.detectorLabels.shape[0]:
                    raise PydanticCustomError(
                        "conflicting",
                        "Field detectorIndex and detectorLabels should match"
                    )
        return self

    # detectorIndex matches detectorPos2D/detectorPos3D
    @model_validator(mode='after')
    def match_detectorindex_detectorpos(self) -> "Nirs":
        for dat in self.data:
            if dat.measurementLists is not MISSING:
                detector_indices = dat.measurementLists.detectorIndex
            elif dat.measurementList is not MISSING:
                detector_indices = [ml.detectorIndex for ml in dat.measurementList]
            if self.probe.detectorPos2D is not MISSING:
                if np.max(detector_indices) > self.probe.detectorPos2D.shape[0]:
                    raise PydanticCustomError(
                        "conflicting",
                        "Field detectorIndex and detectorPos2D should match"
                    )
            if self.probe.detectorPos3D is not MISSING:
                if np.max(detector_indices) > self.probe.detectorPos3D.shape[0]:
                    raise PydanticCustomError(
                        "conflicting",
                        "Field detectorIndex and detectorPos3D should match"
                    )
        return self

    # wavelengthIndex matches wavelengths
    @model_validator(mode='after')
    def match_wavelengthindex_wavelengths(self) -> "Nirs":
        for dat in self.data:
            if dat.measurementLists is not MISSING:
                wavelength_indices = dat.measurementLists.wavelengthIndex
            elif dat.measurementList is not MISSING:
                wavelength_indices = [ml.wavelengthIndex for ml in dat.measurementList]
            if np.max(wavelength_indices) > self.probe.wavelengths.shape[0]:
                raise PydanticCustomError(
                    "conflicting",
                    "Field wavelengthIndex and wavelengths should match"
                )
        return self

    # Modality-specific probe params required and indexed by dataTypeIndex
    @model_validator(mode='after')
    def check_modality_probe_params(self) -> "Nirs":
        for lo, hi, fields in [
            (101, 200, ["frequencies"]),
            (201, 300, ["timeDelays", "timeDelayWidths"]),
            (301, 400, ["momentOrders"]),
            (401, 500, ["correlationTimeDelays", "correlationTimeDelayWidths"]),
        ]:
            for dat in self.data:
                if dat.measurementLists is not MISSING:
                    data_types = np.asarray(dat.measurementLists.dataType)
                    data_type_indices = np.asarray(dat.measurementLists.dataTypeIndex)
                elif dat.measurementList is not MISSING:
                    data_types = np.array(
                        [ml.dataType for ml in dat.measurementList]
                    )
                    data_type_indices = np.array(
                        [ml.dataTypeIndex for ml in dat.measurementList]
                    )
                else:
                    continue
                mask = (data_types >= lo) & (data_types <= hi)
                if not np.any(mask):
                    continue
                for field in fields:
                    value = getattr(self.probe, field)
                    if value is MISSING:
                        raise PydanticCustomError(
                            "missing",
                            f"Field {field} is required for dataType {lo}-{hi}"
                        )
                    if np.max(data_type_indices[mask]) > value.shape[0]:
                        raise PydanticCustomError(
                            "conflicting",
                            f"Field dataTypeIndex and {field} should match"
                        )
        return self

    # wavelengthsEmission required for fluorescence data types
    @model_validator(mode='after')
    def require_wavelengthsemission_for_fluorescence(self) -> "Nirs":
        if self.probe.wavelengthsEmission is not MISSING:
            return self
        for dat in self.data:
            if dat.measurementLists is not MISSING:
                data_types = dat.measurementLists.dataType
            elif dat.measurementList is not MISSING:
                data_types = [ml.dataType for ml in dat.measurementList]
            else:
                continue
            if np.any(np.isin(data_types, FLUORESCENCE_DATA_TYPES)):
                raise PydanticCustomError(
                    "missing",
                    "Field wavelengthsEmission is required for fluorescence dataType"
                )
        return self


# LEVEL -2 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
class MetaDataTags(BaseModelAllowExtra):
    SubjectID: str | bytes
    MeasurementDate: str | bytes
    MeasurementTime: str | bytes
    LengthUnit: str | bytes
    TimeUnit: str | bytes
    FrequencyUnit: str | bytes


class Data(BaseModelWarnExtra):
    name: str | bytes | MISSING = MISSING
    dataTimeSeries: Float2D
    time: Float1D
    dataOffset: Float1D | MISSING = MISSING
    measurementList: list[MeasurementList] | MISSING = MISSING  # indexed
    measurementLists: MeasurementLists | MISSING = MISSING  # simple

    # measurementList XOR measurementLists
    @model_validator(mode='after')
    def require_measurementlist_xor_measurementlists(self) -> "Data":
        if (
            self.measurementList is not MISSING
            and self.measurementLists is not MISSING
        ):
            raise PydanticCustomError(
                "conflicting",
                "Field measurementList and measurementLists cannot both be present"
            )
        if self.measurementList is MISSING and self.measurementLists is MISSING:
            raise PydanticCustomError(
                "missing",
                "One of measurementList or measurementLists is required"
            )
        return self

    # dataTimeSeries matches measurementList
    @model_validator(mode='after')
    def match_datatimeseries_measurementlist(self) -> "Data":
        if self.measurementList is not MISSING:
            if len(self.measurementList) != self.dataTimeSeries.shape[1]:
                raise PydanticCustomError(
                    "conflicting",
                    "Field dataTimeSeries and measurementList should match"
                )
        return self

    # dataTimeSeries matches measurementLists
    @model_validator(mode='after')
    def match_datatimeseries_measurementlists(self) -> "Data":
        if self.measurementLists is not MISSING:
            ml_shapes = [
                getattr(self.measurementLists, name).shape[0]
                for name in MeasurementLists.model_fields
                if getattr(self.measurementLists, name) is not MISSING
            ]
            if not all(s == self.dataTimeSeries.shape[1] for s in ml_shapes):
                raise PydanticCustomError(
                    "conflicting",
                    "Field dataTimeSeries and measurementLists should match"
                )
        return self

    # dataTimeSeries matches dataOffset
    @model_validator(mode='after')
    def match_datatimeseries_dataoffset(self) -> "Data":
        if self.dataOffset is not MISSING:
            if self.dataOffset.shape[0] != self.dataTimeSeries.shape[1]:
                raise PydanticCustomError(
                    "conflicting",
                    "Field dataTimeSeries and dataOffset should match"
                )
        return self

    # dataTimeSeries matches time
    @model_validator(mode='after')
    def match_datatimeseries_time(self) -> "Data":
        if self.time.shape[0] != 2:
            if self.time.shape[0] != self.dataTimeSeries.shape[0]:
                raise PydanticCustomError(
                    "conflicting",
                    "Field dataTimeSeries and time should match"
                )
        return self


class Stim(BaseModelWarnExtra):
    name: str | bytes
    data: Float2D
    dataLabels: String1D | MISSING = MISSING

    # data has at least 3 columns
    @field_validator("data")
    @classmethod
    def check_shape_data(cls, v: Float2D) -> Float2D:
        if v.shape[1] < 3:
            raise PydanticCustomError(
                "shape",
                "Field data should have at least 3 columns"
            )
        return v

    # dataLabels matches data
    @model_validator(mode='after')
    def match_datalabels_data(self) -> "Stim":
        if self.dataLabels is not MISSING:
            if self.data.shape[1] != self.dataLabels.shape[0]:
                raise PydanticCustomError(
                    "conflicting",
                    "Field dataLabels and data should match"
                )
        return self


class Probe(BaseModelWarnExtra):
    wavelengths: Float1D
    wavelengthsEmission: Float1D | MISSING = MISSING
    sourcePos2D: Float2D | MISSING = MISSING
    sourcePos3D: Float2D | MISSING = MISSING
    detectorPos2D: Float2D | MISSING = MISSING
    detectorPos3D: Float2D | MISSING = MISSING
    frequencies: Float1D | MISSING = MISSING
    timeDelays: Float1D | MISSING = MISSING
    timeDelayWidths: Float1D | MISSING = MISSING
    momentOrders: Float1D | MISSING = MISSING
    correlationTimeDelays: Float1D | MISSING = MISSING
    correlationTimeDelayWidths: Float1D | MISSING = MISSING
    sourceLabels: String2D | MISSING = MISSING  # FIXME
    detectorLabels: String1D | MISSING = MISSING
    landmarkPos2D: Float2D | MISSING = MISSING
    landmarkPos3D: Float2D | MISSING = MISSING
    landmarkLabels: String1D | MISSING = MISSING
    coordinateSystem: str | bytes | MISSING = MISSING
    coordinateSystemDescription: str | bytes | MISSING = MISSING

    # sourcePos2D OR sourcePos3D
    @model_validator(mode='after')
    def require_sourcepos2d_or_sourcepos3d(self) -> "Probe":
        if self.sourcePos2D is MISSING and self.sourcePos3D is MISSING:
            raise PydanticCustomError(
                "missing",
                "At least one of sourcePos2D or sourcePos3D is required"
            )
        return self

    # detectorPos2D OR detectorPos3D
    @model_validator(mode='after')
    def require_detectorpos2d_or_detectorpos3d(self) -> "Probe":
        if self.detectorPos2D is MISSING and self.detectorPos3D is MISSING:
            raise PydanticCustomError(
                "missing",
                "At least one of detectorPos2D or detectorPos3D is required"
            )
        return self

    # sourcePos2D has 2 columns
    @field_validator("sourcePos2D")
    @classmethod
    def check_shape_sourcepos2d(cls, v: Float2D) -> Float2D:
        if v.shape[1] != 2:
            raise PydanticCustomError(
                "shape",
                "Field sourcePos2D should have 2 columns"
            )
        return v

    # sourcePos3D has 3 columns
    @field_validator("sourcePos3D")
    @classmethod
    def check_shape_sourcepos3d(cls, v: Float2D) -> Float2D:
        if v.shape[1] != 3:
            raise PydanticCustomError(
                "shape",
                "Field sourcePos3D should have 3 columns"
            )
        return v

    # detectorPos2D has 2 columns
    @field_validator("detectorPos2D")
    @classmethod
    def check_shape_detectorpos2d(cls, v: Float2D) -> Float2D:
        if v.shape[1] != 2:
            raise PydanticCustomError(
                "shape",
                "Field detectorPos2D should have 2 columns"
            )
        return v

    # detectorPos3D has 3 columns
    @field_validator("detectorPos3D")
    @classmethod
    def check_shape_detectorpos3d(cls, v: Float2D) -> Float2D:
        if v.shape[1] != 3:
            raise PydanticCustomError(
                "shape",
                "Field detectorPos3D should have 3 columns"
            )
        return v

    # landmarkPos2D has at least 2 columns
    @field_validator("landmarkPos2D")
    @classmethod
    def check_shape_landmarkpos2d(cls, v: Float2D) -> Float2D:
        if v.shape[1] < 2:
            raise PydanticCustomError(
                "shape",
                "Field landmarkPos2D should have at least 2 columns"
            )
        return v

    # landmarkPos3D has at least 3 columns
    @field_validator("landmarkPos3D")
    @classmethod
    def check_shape_landmarkpos3d(cls, v: Float2D) -> Float2D:
        if v.shape[1] < 3:
            raise PydanticCustomError(
                "shape",
                "Field landmarkPos3D should have at least 3 columns"
            )
        return v

    # Warn if unrecognized coordinateSystem
    @model_validator(mode='after')
    def check_coordinatesystem(self, info: ValidationInfo) -> "Probe":
        report = info.context.get("report") if info.context else None
        if report is not None and self.coordinateSystem is not MISSING:
            coordinate_system = (
                self.coordinateSystem.decode()
                if isinstance(self.coordinateSystem, bytes)
                else self.coordinateSystem
            )
            if coordinate_system not in RECOGNIZED_COORDINATE_SYSTEMS:
                report.add_warning(
                    "Value of coordinateSystem is not recognized (see Appendix)"
                )
        return self

    # Warn if missing coordinateSystemDescription with unrecognized coordinateSystem
    @model_validator(mode='after')
    def check_coordinatesystemdescription(self, info: ValidationInfo) -> "Probe":
        report = info.context.get("report") if info.context else None
        if report is not None and self.coordinateSystem is not MISSING:
            coordinate_system = (
                self.coordinateSystem.decode()
                if isinstance(self.coordinateSystem, bytes)
                else self.coordinateSystem
            )
            if (
                coordinate_system not in RECOGNIZED_COORDINATE_SYSTEMS
                and self.coordinateSystemDescription is MISSING
            ):
                report.add_warning(
                    "Field coordinateSystemDescription is required if "
                    "coordinateSystem is not recognized"
                )
        return self


class Aux(BaseModelWarnExtra):
    name: str | bytes
    dataTimeSeries: Float2D
    dataUnit: str | bytes | MISSING = MISSING
    time: Float1D
    timeOffset: Float1D | MISSING = MISSING

    # dataTimeSeries matches time
    @model_validator(mode='after')
    def match_datatimeseries_time(self) -> "Aux":
        if self.time.shape[0] != 2:
            if self.time.shape[0] != self.dataTimeSeries.shape[0]:
                raise PydanticCustomError(
                    "conflicting",
                    "Field dataTimeSeries and time should match"
                )
        return self


# LEVEL -3 ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
class MeasurementList(BaseModelWarnExtra):
    sourceIndex: NonNegativeInt
    detectorIndex: NonNegativeInt
    wavelengthIndex: NonNegativeInt
    wavelengthActual: StrictFloat | MISSING = MISSING
    wavelengthEmissionActual: StrictFloat | MISSING = MISSING
    dataType: NonNegativeInt
    dataUnit: str | bytes | MISSING = MISSING
    dataTypeLabel: str | bytes | MISSING = MISSING
    dataTypeIndex: NonNegativeInt
    sourcePower: StrictFloat | MISSING = MISSING
    detectorGain: StrictFloat | MISSING = MISSING

    # Warn if null index
    @field_validator("sourceIndex", "detectorIndex", "wavelengthIndex", "dataTypeIndex")
    @classmethod
    def check_non_null(
        cls, v: NonNegativeInt, info: ValidationInfo
    ) -> NonNegativeInt:
        report = info.context.get("report") if info.context else None
        if report is not None and v == 0:
            report.add_warning(
                f"An index of zero in {info.field_name} is usually undefined"
            )
        return v

    # Warn if unrecognized dataTypeLabel
    @field_validator("dataTypeLabel")
    @classmethod
    def check_recognized_datatypelabel(
        cls, v: str | bytes, info: ValidationInfo
    ) -> str | bytes:
        report = info.context.get("report") if info.context else None
        if report is not None:
            data_type_label = v.decode() if isinstance(v, bytes) else v
            if data_type_label not in RECOGNIZED_DATA_TYPE_LABELS:
                report.add_warning(
                    f"Value of {info.field_name} is not recognized (see Appendix)"
                )
        return v

    # Warn if unrecognized dataType
    @field_validator("dataType")
    @classmethod
    def check_recognized_datatype(
        cls, v: NonNegativeInt, info: ValidationInfo
    ) -> NonNegativeInt:
        report = info.context.get("report") if info.context else None
        if report is not None and v not in RECOGNIZED_DATA_TYPES:
            report.add_warning(
                f"Value of {info.field_name} is not recognized (see Appendix)"
            )
        return v

    # dataTypeLabel IF dataType 99999
    @model_validator(mode='after')
    def require_datatypelabel(self) -> "MeasurementList":
        if self.dataType == 99999 and self.dataTypeLabel is MISSING:
            raise PydanticCustomError(
                "missing",
                "Field dataTypeLabel is required when dataType is 99999"
            )
        return self


class MeasurementLists(BaseModelWarnExtra):
    sourceIndex: NonNegativeInt1D
    detectorIndex: NonNegativeInt1D
    wavelengthIndex: NonNegativeInt1D
    wavelengthActual: Float1D | MISSING = MISSING
    wavelengthEmissionActual: Float1D | MISSING = MISSING
    dataType: NonNegativeInt1D
    dataUnit: String1D | MISSING = MISSING
    dataTypeLabel: String1D | MISSING = MISSING
    dataTypeIndex: NonNegativeInt1D
    sourcePower: Float1D | MISSING = MISSING
    detectorGain: Float1D | MISSING = MISSING

    # Warn if null index
    @field_validator("sourceIndex", "detectorIndex", "wavelengthIndex", "dataTypeIndex")
    @classmethod
    def check_non_null(
        cls, v: NonNegativeInt1D, info: ValidationInfo
    ) -> NonNegativeInt1D:
        report = info.context.get("report") if info.context else None
        if report is not None and np.any(v == 0):
            report.add_warning(
                f"An index of zero in {info.field_name} is usually undefined"
            )
        return v

    # Warn if unrecognized dataTypeLabel
    @field_validator("dataTypeLabel")
    @classmethod
    def check_recognized_datatypelabel(
        cls, v: String1D, info: ValidationInfo
    ) -> String1D:
        report = info.context.get("report") if info.context else None
        if report is not None:
            v_str = np.array([s.decode() if isinstance(s, bytes) else s for s in v])
            if np.any(~np.isin(v_str, RECOGNIZED_DATA_TYPE_LABELS)):
                report.add_warning(
                    f"Value of {info.field_name} is not recognized (see Appendix)"
                )
        return v

    # Warn if unrecognized dataType
    @field_validator("dataType")
    @classmethod
    def check_recognized_datatype(
        cls, v: NonNegativeInt1D, info: ValidationInfo
    ) -> NonNegativeInt1D:
        report = info.context.get("report") if info.context else None
        if report is not None and np.any(~np.isin(v, RECOGNIZED_DATA_TYPES)):
            report.add_warning(
                f"Value of {info.field_name} is not recognized (see Appendix)"
            )
        return v

    # dataTypeLabel IF dataType 99999
    @model_validator(mode='after')
    def require_datatypelabel(self) -> "MeasurementLists":
        if np.any(self.dataType == 99999) and self.dataTypeLabel is MISSING:
            raise PydanticCustomError(
                "missing",
                "Field dataTypeLabel is required when dataType is 99999"
            )
        return self


# ======================================================================================
# SNIRF READER
# ======================================================================================
def read_snirf(file_path, verbose=False):
    """
    Read a SNIRF file, logging potential errors and warnings.

    Parameters
    ----------
    file_path : str
        Path of the SNIRF file to load.

    verbose : bool
        Whether to print validation info. Defaults to ``False``.

    Returns
    -------
    snirf : SNIRFModel
        The loaded SNIRF Pydantic model object.
    """
    snirf = None

    if not file_path.endswith('.snirf'):
        print(f"{RED}ERROR: Valid SNIRF files must end with .snirf{RESET}")

    else:
        report = ValidationInfoReport() if verbose else None
        try:
            with h5py.File(file_path, "r") as f:
                data = load_snirf_group(
                    f, os.path.basename(file_path), report=report
                )
            snirf = SNIRFModel.model_validate(data, context={"report": report})
        except (OSError, ValidationError) as e:
            print(f"{RED}{e}{RESET}")
        finally:
            if verbose is True:
                if snirf is not None:
                    print(f"{GREEN}Valid SNIRFModel{RESET}")
                report.print_warnings()

    return snirf


# ======================================================================================
# MAIN (SNIRF VALIDATOR)
# ======================================================================================
def main():
    import argparse
    print("===============")
    print("SNIRF VALIDATOR")
    print("---------------")
    parser = argparse.ArgumentParser(description='Validate a SNIRF file.')
    parser.add_argument('filename', type=str, help='Path to the SNIRF file')
    args = parser.parse_args()
    if read_snirf(args.filename, verbose=True) is None:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
