# syntax=docker/dockerfile:1
#
# c2o-web and every engineering tool in tools/ (MIT), for tools.<domain>.
# Built by sim/docker/compose.yaml (service "tools") with the REPOSITORY ROOT as
# context; Dockerfile.dockerignore next to this file lets in only tools/, the
# EOSAT-1 configuration (read-only input of the tools), O1's numbers.json and the
# book fonts the tools' figures use. No sim/ code enters this image.
#
#   docker build -f tools/c2o_web/Dockerfile -t c2o-tools-web .      (from the repo root)
#
# Every tools/<name>/ with a pyproject.toml is installed (editable, so each
# tool finds its examples/ and benchmarks/ beside its package). A new tool
# appears on the site by being in tools/ and rebuilding: nothing to list here.
# A tool that fails to install does not stop the build: its name goes to
# /opt/c2o/tools-not-installed.txt and the index page says so.

FROM python:3.13-slim

LABEL org.opencontainers.image.title="c2o-tools-web" \
      org.opencontainers.image.description="C2O engineering tools and their web front-end (tools.<domain>)" \
      org.opencontainers.image.licenses="MIT"

ENV PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1 PIP_NO_CACHE_DIR=1 \
    C2O_WEB_DATA=/data C2O_WEB_SKIPPED_FILE=/opt/c2o/tools-not-installed.txt \
    MPLBACKEND=Agg

WORKDIR /opt/c2o
COPY tools/ tools/
COPY sim/configs/eosat1/ sim/configs/eosat1/
COPY books/ books/
COPY design/docs/assets/fonts/ design/docs/assets/fonts/

RUN pip install "PyJWT[crypto]>=2.8" \
 && pip install -e tools/c2o_core -e tools/c2o_web \
 && : > tools-not-installed.txt \
 && for d in tools/*/; do \
        n="$(basename "$d")"; \
        case "$n" in c2o_core|c2o_web) continue ;; esac; \
        [ -f "$d/pyproject.toml" ] || continue; \
        pip install -e "$d" || { echo "$n" >> tools-not-installed.txt; echo "NOT INSTALLED: $n"; }; \
    done \
 && c2o-web --list \
 && useradd --uid 10003 --no-create-home --shell /usr/sbin/nologin c2oweb \
 && mkdir -p /data && chown 10003:10003 /data

# GenCube (https://github.com/FNewland/GenCube, MIT, public): the shared core that reads part
# records and checks a stack against the backbone profile. the tools image uses it when it is importable and
# falls back when it is not ("not checked: pin data missing", never a pass), so a failed download
# here does not stop the build: it is printed and the image is built without GenCube.
# Only the public tier is installed. No private store is mounted, so no vendor pin data is on the
# server. GENCUBE_REF pins one commit; change it in both design/Dockerfile.web and
# tools/c2o_web/Dockerfile (tools/c2o_core/tests/test_gencube_pin.py checks that they agree).
ARG GENCUBE_URL=https://github.com/FNewland/GenCube
ARG GENCUBE_REF=97aabc7ab5c52d0e64259538aac8a48cb67c0898
ENV GENCUBE_ROOT=/opt/gencube GENCUBE_CATALOGUE=/opt/gencube
RUN ( mkdir -p /opt/gencube /tmp/gencube-src \
   && python -c "import io,sys,tarfile,urllib.request as u; tarfile.open(fileobj=io.BytesIO(u.urlopen(sys.argv[1],timeout=120).read())).extractall('/tmp/gencube-src',filter='data')" \
        "${GENCUBE_URL}/archive/${GENCUBE_REF}.tar.gz" \
   && cp -a /tmp/gencube-src/*/. /opt/gencube/ \
   && rm -rf /tmp/gencube-src \
   && pip install --no-cache-dir -e /opt/gencube \
   && python -c "import gencube.core as c; print('GenCube installed:', len(c.Catalogue(root='/opt/gencube', use_private=False).ids('part')), 'public part records')" \
    ) || echo "NOT INSTALLED: GenCube (${GENCUBE_REF}); the tools image runs without it"

USER 10003
EXPOSE 8100
CMD ["c2o-web", "--host", "0.0.0.0", "--port", "8100"]
