# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.packages.parallelio.package import Parallelio
from spack.package import *


class Parallelio(Parallelio):

    maintainers("manodeep", "anton-seaice")

    variant("accessnri", default=False, sticky=True, when="@2.6.0:2.6.10", description="Add ACCESS-NRI patches")

    with when("+accessnri"):
        # PIOc_Init_Intracomm rejected valid num_iotasks/stride settings, source and test
        # changes from https://github.com/NCAR/ParallelIO/pull/2030
        patch("pr2030.patch")

        # Stack overflows and a buffer over-read in netCDF serial read/write, netCDF-only
        # subset of https://github.com/NCAR/ParallelIO/pull/2031
        patch("pr2031-netcdf-only.patch")

    # PIO 2.6.5+ rejects the netCDF-4 iotypes at runtime (including
    # make check) with netcdf-c 4.10 (https://github.com/NCAR/ParallelIO/issues/2026)
    patch("pio-netcdf-4.10-iotypes.patch", when="@2.6.5:2.6.10 ^netcdf-c@4.10:")

    def check(self):
        with working_dir(self.build_directory):
            # Parallel test builds race on a duplicated Fortran module
            # (https://github.com/NCAR/ParallelIO/issues/2032)
            make("check", parallel=False)
