from spack_repo.builtin.packages.parallelio.package import Parallelio
from spack.package import *

class Parallelio(Parallelio):

    variant("accessnri", default=False, sticky=True, description="add ACCESS-NRI patches for PIO to prevent stack overflow (netCDF4 only)")
    patch("pio_pr2031_netcdf_only.patch", when="+accessnri @2.6.0:2.6.10")