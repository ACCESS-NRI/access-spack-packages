# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.packages.parallelio.package import Parallelio
from spack.package import *


class Parallelio(Parallelio):

    maintainers("manodeep", "anton-seaice")

    variant("accessnri", default=False, sticky=True, description="Add ACCESS-NRI patches")

    # Fixes for https://github.com/ACCESS-NRI/access-spack-packages/issues/545.
    # All three patches apply to, and build with, every release from 2.6.0 to 2.6.10.
    with when("+accessnri @2.6.0:2.6.10"):
        # PIOc_Init_Intracomm rejected valid num_iotasks/stride settings
        # (https://github.com/NCAR/ParallelIO/issues/1986). Source changes from
        # https://github.com/NCAR/ParallelIO/pull/2030, without its test.
        patch("pr2030.patch")

        # Stack overflows in the netCDF serial read/write paths, and an over-read of
        # the serial read buffer (https://github.com/NCAR/ParallelIO/issues/2029).
        # NetCDF-only subset of https://github.com/NCAR/ParallelIO/pull/2031.
        patch("pr2031-netcdf-only.patch")

        # Test-only: tests/general/pio_rearr_opts.F90 and pio_rearr_opts2.F90 both
        # define MODULE pio_rearr_opts_tgv, so building the tests in parallel races
        # on its .mod file. Renames the second module; nothing installed changes.
        patch("pio_rearr_opts2-unique-module-name.patch")


    def check(self):
        with working_dir(self.build_directory):
            # Without pio_rearr_opts2-unique-module-name.patch the tests can't be
            # built in parallel, so only use -j when that patch is applied.
            make("check", parallel=self.spec.satisfies("+accessnri @2.6.0:2.6.10"))
