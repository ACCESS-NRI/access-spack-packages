from spack_repo.builtin.packages.esmf.package import Esmf, MakefileBuilder
from spack.package import *

class Esmf(Esmf):
    variant("accessnri", default=False, sticky=True, description="add ACCESS-NRI patches for ESMF to prevent invalid memory access in the bundled Zoltan submodule")

    patch("zoltan_partdist_builtin_ops.patch", when="+accessnri @8.4.2:8.9.1")
