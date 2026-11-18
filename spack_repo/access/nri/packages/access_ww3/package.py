# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cmake import CMakePackage
from spack.package import *

class AccessWw3(CMakePackage):
    """WAVEWATCH III® is a community wave modeling framework that includes the
    latest scientific advancements in the field of wind-wave modeling and
    dynamics. This package builds using the Access3Share common libraries for
    ACCESS3 models."""

    homepage = "https://github.com/noaa-emc/ww3/"
    git = "https://github.com/ACCESS-NRI/WW3"
    maintainers("anton-seaice", "harshula")
    license("LGPL-3.0-only", checked_by="anton-seaice")

    version("stable", branch="dev/2026.03", preferred=True)   # need to update branch for new major versions
    version("2026.03.002", tag="2026.03.002", commit="f9a4ab3e4f2649d24d197300926c102475719fcf")
    version("2026.03.001", tag="2026.03.001", commit="0a23b2c358150b420919f47545ae81b76fa39a0f")
    version("2026.03.000", tag="2026.03.000", commit="1845b8c17321e8625829f8edad763f44722cfeac")
    version("2025.08.000", tag="2025.08.000", commit="5ccdad475003c711ccb660039847759cc952519f")
    version("2025.03.0", tag="2025.03.0", commit="d980dececb8843da1769470f24bc633982073db6")

    variant("openmp", default=False, sticky=True, description="Enable OpenMP")
    variant(
        "access3",
        default=True,
        sticky=True,
        description="Install WW3 as library for Access3 models"
    )

    depends_on("c", type="build")
    depends_on("fortran", type="build")

    depends_on("access3-share", when="+access3")
    depends_on("cmake@3.18:", type="build")
    depends_on("mpi", type=("build", "link", "run", "test"))
    depends_on("netcdf-fortran@4.6.0:")

    def cmake_args(self):
        args = [
            self.define_from_variant("WW3_OPENMP", "openmp"),
            self.define_from_variant("WW3_ACCESS3", "access3"),
        ]

        return args
