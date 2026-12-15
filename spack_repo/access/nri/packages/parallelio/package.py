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
        # (https://github.com/NCAR/ParallelIO/issues/1986). Source and test changes
        # from https://github.com/NCAR/ParallelIO/pull/2030 (the old test expects
        # the settings this fix allows to be rejected).
        patch("pr2030.patch")

        # Stack overflows in the netCDF serial read/write paths, and an over-read of
        # the serial read buffer (https://github.com/NCAR/ParallelIO/issues/2029).
        # NetCDF-only subset of https://github.com/NCAR/ParallelIO/pull/2031, plus
        # zeroing the stack io_desc_t in tests/cunit/test_rearr.c, since
        # compute_maxIObuffersize() now reads its llen.
        patch("pr2031-netcdf-only.patch")

        # Test-only: tests/general/pio_rearr_opts.F90 and pio_rearr_opts2.F90 both
        # define MODULE pio_rearr_opts_tgv, so building the tests in parallel races
        # on its .mod file. Renames the second module; nothing installed changes.
        patch("pio_rearr_opts2-unique-module-name.patch")

    # Not specific to ACCESS-NRI: from 2.6.5, PIO only accepts the netCDF-4 iotypes
    # if netcdf_meta.h has NC_HAS_NC4 (gone since netcdf-c 4.9.3) or
    # NC_VERSION_PATCH > 2, so with netcdf-c 4.10.0 every NETCDF4C/NETCDF4P file
    # create fails with PIO_EINVAL. Still present in 2.7.0.
    patch("pio-netcdf-4.10-iotypes.patch", when="@2.6.5:2.6.10 ^netcdf-c@4.10:")

    def check(self):
        with working_dir(self.build_directory):
            # Without pio_rearr_opts2-unique-module-name.patch the tests can't be
            # built in parallel, so only use -j when that patch is applied.
            make("check", parallel=self.spec.satisfies("+accessnri @2.6.0:2.6.10"))
