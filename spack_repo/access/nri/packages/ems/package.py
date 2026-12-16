# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.makefile import MakefilePackage
from spack.package import *


class Ems(MakefilePackage):
    """CSIRO Environmental Modelling Suite, including SHOC and COMPAS."""

    homepage = "https://github.com/csiro-coasts/EMS"
    git = "https://github.com/csiro-coasts/EMS.git"

    # Custom CSIRO license. Free and open to use with conditions, see LICENSE.md 
    # in the source tree for details.
    license("LicenseRef-CSIRO-EMS", checked_by="aidan")

    maintainers("aidan", "helenmacdonald", "frizwi")

    version("1.5.3", tag="v1.5.3", commit="a0f8eb016cebb64470c01407d1362d5ecba61343")

    variant("openmp", default=True, sticky=True, description="Enable OpenMP")

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("netcdf-c")
    depends_on("metis@5:~int64")
    # EMS uses double-precision JIGSAW mesh values; develop uses single precision.
    depends_on("jigsaw@0.9.14")

    def setup_build_environment(self, env):
        env.set("NETCDF_ROOT", self.spec["netcdf-c"].prefix)
        env.append_flags(
            "CFLAGS",
            "-std=gnu99 -fgnu89-inline -Wno-implicit-function-declaration",
        )

    def edit(self, spec, prefix):
        if spec.satisfies("platform=darwin"):
            # Upstream's library search does not recognize macOS shared libraries.
            filter_file(
                "for ac_extension in a so sl;",
                "for ac_extension in a so sl dylib;",
                "conf/configure",
                string=True,
            )
            # macOS lacks values.h; use the standard floating-point limits instead.
            filter_file("#include <values.h>", "#include <float.h>", "lib/geom/poly.c", string=True)
            # MAXDOUBLE comes from values.h; DBL_MAX is its standard equivalent.
            filter_file("MAXDOUBLE", "DBL_MAX", "lib/geom/poly.c", string=True)
            # The grid code needs integer limits, not the unavailable values.h.
            filter_file("#include <values.h>", "#include <limits.h>", "lib/grid/xytoij.c", string=True)
        # Keep GNU-style C inline semantics out of C++ compilation.
        lib_makefile = FileFilter("lib/makefile.in")
        lib_makefile.filter(
            r"^ CFLAGS= -I\./include @CFLAGS@ @PROJINC@",
            " CFLAGS= -I./include @CFLAGS@ @PROJINC@\n"
            " CXXFLAGS= -I./include @CXXFLAGS@ @PROJINC@ @PTHREAD_CFLAG@ @OPENMP_CFLAGS@",
        )
        lib_makefile.filter(
            r"\$\(CC\) \$\(CFLAGS\) \$\(NETCDFINC\)",
            "$(CXX) $(CXXFLAGS) $(NETCDFINC)",
        )

        for directory in ("model/hd", "model/hd-us"):
            makefile = FileFilter("{0}/makefile.in".format(directory))
            makefile.filter(
                r"^ CFLAGS=@CFLAGS@ @PTHREAD_CFLAG@ @OPENMP_CFLAGS@",
                " CFLAGS=@CFLAGS@ @PTHREAD_CFLAG@ @OPENMP_CFLAGS@\n"
                " CXXFLAGS=@CXXFLAGS@ @PTHREAD_CFLAG@ @OPENMP_CFLAGS@",
            )
            makefile.filter(r"\$\(CXX\) -c \$\(CFLAGS\)", "$(CXX) -c $(CXXFLAGS)")
            makefile.filter(r"\$\(CXX\) \$\(CFLAGS\)", "$(CXX) $(CXXFLAGS)")

        # COMPAS calls concave_hull without declaring its pointer return type.
        filter_file(
            "point *convex_hull(point *v,  int *count);",
            "point *convex_hull(point *v,  int *count);\n"
            "point *concave_hull(delaunay *, point *, int *, int *, int **);",
            "model/hd-us/include/proto.h",
            string=True,
        )
        configure = Executable("./conf/configure")
        configure_args = [
            "--prefix={0}".format(prefix),
            "--with-metis={0}".format(spec["metis"].prefix),
        ]
        if spec.satisfies("+openmp"):
            configure_args.append("--enable-omp")
        configure(*configure_args)

        # Link COMPAS against Spack's JIGSAW rather than the bundled copy.
        makefile = FileFilter("model/hd-us/makefile")
        makefile.filter(r"^JIGSAWINC=.*", "JIGSAWINC=-I{0}".format(spec["jigsaw"].prefix.include))
        makefile.filter(r"^JIGSAWLIB=.*", "JIGSAWLIB=-L{0} -ljigsaw".format(spec["jigsaw"].prefix.lib))
        makefile.filter(r" -Xlinker -rpath=[^ ]*/ext/jigsaw/lib", "")
        # Replace the bundled JIGSAW's hard-coded version in COMPAS output.
        filter_file(
            r"jigsaw\\t\\t 0\.9\.7\\text",
            r"jigsaw\\t\\t {0}\\text".format(spec["jigsaw"].version),
            "model/hd-us/control/main.c",
        )

    def build(self, spec, prefix):
        # The upstream top-level makefile masks failures in its recursive loop.
        for directory in (
            "lib",
            "model/lib/ecology",
            "model/lib/sediments",
            "model/lib/tracerstats",
            "model/lib/waves",
            "model/hd",
            "model/hd-us",
        ):
            make("-C", directory)

    def install(self, spec, prefix):
        mkdirp(prefix.bin)
        mkdirp(prefix.log)
        install("model/hd/shoc", prefix.bin)
        install("model/hd-us/compas", prefix.bin)
        install("LICENSE.md", prefix)
        install("config.log", prefix.log)
