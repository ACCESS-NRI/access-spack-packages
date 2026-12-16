# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

# Spack finds a package's builder by looking up the builder class name in the
# module that defines the package class, so the builtin ESMF builders must be
# imported here.  Without MakefileBuilder the generic one is used and the
# ESMF_* build environment is never set; PythonPipBuilder is needed for +python.
from spack_repo.builtin.packages.esmf.package import Esmf, MakefileBuilder, PythonPipBuilder  # noqa: F401
from spack.package import *


class Esmf(Esmf):

    maintainers("manodeep", "anton-seaice")

    variant("accessnri", default=False, sticky=True, when="@8.0.1:8.9.1", description="Add ACCESS-NRI patches")

    # Out-of-bounds write in the bundled Zoltan with OpenMPI 5
    # (https://github.com/ACCESS-NRI/access-spack-packages/issues/545).
    # Upstream PR: https://github.com/esmf-org/esmf/pull/619. This patch fixes it
    # with built-in MPI reductions instead, as suggested in review.
    # lb_balance.c is identical in every release from 8.0.1 to 8.9.1, and the
    # patched file builds in each.
    patch("pr619-builtin-ops.patch", when="+accessnri")
