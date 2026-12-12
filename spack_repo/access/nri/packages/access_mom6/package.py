# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cmake import CMakePackage
from spack.package import *


class AccessMom6(CMakePackage):
    """The Modular Ocean Model (MOM) describes the numerical ocean models
    originating from NOAA/GFDL. They are used to simulate ocean currents at both
    regional and global scales, enabling scientists to answer fundamental
    questions about the role of the ocean in the dynamics of the global climate.
    This package builds using the Access3Share common libraries for ACCESS3
    models."""

    homepage = "https://github.com/ACCESS-NRI/MOM6"
    git = "https://github.com/ACCESS-NRI/MOM6.git"
    submodules = True
    maintainers("minghangli-uni", "harshula", "dougiesquire")

    # see license file in https://github.com/ACCESS-NRI/MOM6/blob/e92c971084e185cfd3902f18072320b45d583a54/LICENSE.md
    license("LGPL-3.0-only", when="@2025.02.000:2026.01", checked_by="minghangli-uni")
    license("Apache-2.0", when="@2026.05:,dev-gpu", checked_by="dougiesquire")

    version("stable", branch="2026.11", preferred=True)   # need to update branch for new major versions
    # NVHPC GPU offload support (+openmp_offload); not in any release yet, see
    # https://github.com/ACCESS-NRI/MOM6/pull/77
    version("dev-gpu", branch="dev/gpu")
    version("2026.11.000", tag="2026.11.000", commit="67ac459a870372751cf0b15bbd1b49614139d43a")
    version("2026.05.003", tag="2026.05.003", commit="d11a149ccba676d524312328f7eb62560a156dc3")
    version("2026.05.002", tag="2026.05.002", commit="6432010e3ab29df43994adabb413b69fe718d94c")
    version("2026.05.001", tag="2026.05.001", commit="4dfe73f8e483500dcc576b2a343317e1b0fc9ef2")
    version("2026.05.000", tag="2026.05.000", commit="1300cda7cd1aeda5f41a10738e52ca2958dcb7ea")
    version("2026.01.001", tag="2026.01.001", commit="c664721ebd58c033964b502e7fcdcccd05f02947")
    version("2026.01.000", tag="2026.01.000", commit="3a82c07a999d51cf1cc645edd593d35871c2fba8")
    # NOTE: 2025.08.000 has been deprecated due to a bug: https://github.com/ACCESS-NRI/MOM6/issues/26
    version("2025.08.000", tag="2025.08.000", commit="bc51c1ba407f5ae669b5bbc94b027e852e2c6ac4", deprecated=True)
    version("2025.07.001", tag="2025.07.001", commit="b440191286683b2b8f041baf21e6414418035bcc")
    version("2025.07.000", tag="2025.07.000", commit="7d90a4b1a574b651da30f23777af2481f4ed8022")
    version("2025.02.001", tag="2025.02.001", commit="a5f4397b953f749acecf06f21129c2a20aa578fe")
    version("2025.02.000", tag="2025.02.000", commit="e088c8b7f6c2b18b72edd568aa009e13396ec0c3")

    variant("openmp", default=False, sticky=True, description="Enable OpenMP")
    variant("asymmetric_mem", default=False, sticky=True, description="Use asymmetric memory in MOM6")
    variant(
        "access3",
        default=True,
        sticky=True,
        description="Install MOM6 as library for Access3 models"
    )
    variant(
        "mom6_solo",
        default=False,
        sticky=True,
        description="Install MOM6 solo executable",
        when="@2025.07.001:,dev-gpu"
    )
    variant(
        "openmp_offload",
        default=False,
        sticky=True,
        when="@dev-gpu",
        description="Enable NVHPC OpenMP/OpenACC/do-concurrent GPU offload flags. Requires the "
                    "MOM6_OPENMP_OFFLOAD CMake option, which is only on the dev/gpu branch so "
                    "far, and the NVHPC compiler."
    )
    variant(
        "offload_mem_model",
        default="separate",
        sticky=True,
        values=("unified", "managed", "separate"),
        multi=False,
        when="+openmp_offload",
        description="GPU memory model for +openmp_offload (maps to -gpu=mem:<model>)"
    )
    variant(
        "offload_cc",
        sticky=True,
        values=any_combination_of(
            "35", "50", "60", "61", "70", "75", "80", "86", "87", "88", "89", "90",
            "100", "101", "103", "110", "120", "121",
        ),
        when="+openmp_offload",
        description="GPU compute capabilities to target for +openmp_offload, as any combination "
                    "of the values NVHPC's -gpu=ccXY supports (per `nvc -gpu=help`). E.g. "
                    "offload_cc=70,80,90 for Volta/Ampere/Hopper GPUs (V100/A100/H100). Defaults "
                    "to offload_cc=none, which omits -gpu=cc entirely and leaves the arch "
                    "decision to the compiler (the GPUs detected on the build host, or NVHPC's "
                    "default compute capability if no GPU is detected)."
    )

    conflicts("~access3", when="~mom6_solo", msg="At least one of access3 or mom6_solo must be enabled")
    requires(
        "%fortran=nvhpc",
        when="+openmp_offload",
        msg="+openmp_offload requires the NVHPC Fortran compiler"
    )

    depends_on("c", type="build")
    depends_on("fortran", type="build")

    depends_on("access3-share", when="+access3")
    depends_on("cmake@3.18:", type="build")
    depends_on("mpi", type=("build", "link", "run"))
    depends_on("netcdf-fortran@4.6.0:")
    depends_on("fms@2023.02: precision=64 +large_file ~gfs_phys ~quad_precision")
    depends_on("fms@2025.02: +openmp", when="+openmp")
    depends_on("fms ~openmp", when="~openmp")
    depends_on("access-generic-tracers ~use_access_fms", when="@2025.02.001:,dev-gpu")


    def cmake_args(self):
        args = [
            self.define_from_variant("MOM6_OPENMP", "openmp"),
            self.define_from_variant("MOM6_ASYMMETRIC", "asymmetric_mem"),
            self.define_from_variant("MOM6_ACCESS3", "access3"),
            self.define_from_variant("MOM6_SOLO"),
            self.define_from_variant("MOM6_OPENMP_OFFLOAD", "openmp_offload"),
            self.define_from_variant("MOM6_OFFLOAD_MEM_MODEL", "offload_mem_model"),
        ]

        if self.spec.satisfies("+openmp_offload"):
            offload_cc = self.spec.variants["offload_cc"].value
            if "none" in offload_cc:
                offload_cc = []
            args.append(self.define("MOM6_OFFLOAD_CC", sorted(offload_cc)))

        return args
