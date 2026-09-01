FROM python:3-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    texlive \
    texlive-xetex \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /usr/src/app

COPY resume.py resume.tex resume.cls fontawesome.sty fontawesomesymbols-*.tex ./
COPY fonts/ fonts/

CMD ["python", "resume.py"]
