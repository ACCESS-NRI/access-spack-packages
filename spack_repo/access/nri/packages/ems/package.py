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
        env.append_flags("CFLAGS", "-I{0}".format(self.spec["jigsaw"].prefix.include))
        env.append_flags("CXXFLAGS", "-I{0}".format(self.spec["jigsaw"].prefix.include))
        if (
            self.spec.satisfies("%gcc")
            or self.spec.satisfies("%clang")
            or self.spec.satisfies("%apple-clang")
            or self.spec.satisfies("%intel")
            or self.spec.satisfies("%oneapi")
        ):
            env.append_flags("CFLAGS", "-std=gnu99 -fgnu89-inline")
        else:
            env.append_flags("CFLAGS", "-std=gnu99")

    def edit(self, spec, prefix):
        # Ecology calls these model functions without declarations, which modern C compilers reject.
        filter_file(
            '#include "bio_opt.h"',
            '#include "bio_opt.h"\n'
            "void write_text_att(int, int, const char *, const char *);\n"
            "void write_date_created(int);",
            "model/lib/ecology/include/ecology_internal.h",
            string=True,
        )
        # COMPAS calls concave_hull without declaring its pointer return type.
        filter_file(
            "point *convex_hull(point *v,  int *count);",
            "point *convex_hull(point *v,  int *count);\n"
            "point *concave_hull(delaunay *, point *, int *, int *, int **);",
            "model/hd-us/include/proto.h",
            string=True,
        )
        # Declare the ecology tracer predicate before its first use.
        filter_file(
            "int is_tracer_type_optical(int type);",
            "int is_tracer_type_ecology(int type);\nint is_tracer_type_optical(int type);",
            "model/hd-us/tracers/tracer_info.c",
            string=True,
        )
        # Semaphore fields exist only when pthread support is enabled.
        filter_file(
            "  e->sm_fill = NULL;",
            "#ifdef HAVE_PTHREADS\n  e->sm_fill = NULL;",
            "model/hd/control/scheduler.c",
            "model/hd-us/control/scheduler.c",
            string=True,
        )
        # Close the pthread guard after initializing both semaphore fields.
        filter_file(
            "  e->sm_dump = NULL;",
            "  e->sm_dump = NULL;\n#endif",
            "model/hd/control/scheduler.c",
            "model/hd-us/control/scheduler.c",
            string=True,
        )
        # EMS uses CFLAGS for both C and C++ in some makefiles; keep GNU
        # inline semantics confined to C builds.
        lib_makefile = FileFilter("lib/makefile.in")
        lib_makefile.filter(
            r"^ CFLAGS= -I\./include @CFLAGS@ @PROJINC@",
            " CFLAGS= -I./include @CFLAGS@ @PROJINC@\n"
            " CXXFLAGS= -I./include @CXXFLAGS@ @PROJINC@",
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

        filter_file(
            "aval = calloc(alen, ncw_sizeof(atype));",
            "aval = (char *)calloc(alen, ncw_sizeof(atype));",
            "lib/io/ncw.c",
            string=True,
        )
        filter_file(
            "*vids = malloc(nallocated * sizeof(int));",
            "*vids = (int *)malloc(nallocated * sizeof(int));",
            "lib/io/ncw.c",
            string=True,
        )
        filter_file(
            "*vids = realloc(vids, nallocated * sizeof(int));",
            "*vids = (int *)realloc(vids, nallocated * sizeof(int));",
            "lib/io/ncw.c",
            string=True,
        )
        filter_file(
            "df->type = type;",
            "df->type = (DataFileType)type;",
            "lib/io/datafile.c",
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
