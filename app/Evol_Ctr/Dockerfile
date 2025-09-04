FROM python:3.10 as py3
ENV VIRTUAL_ENV=/opt/venv
RUN python3 -m venv $VIRTUAL_ENV
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

# Install dependencies:
RUN pip install flask gunicorn requests_html deap matplotlib

RUN mkdir /app
COPY ./Evol_Ctr.py /app/Evol_Ctr.py
COPY ./Mod_Ctr.py /app/Mod_Ctr.py
COPY ./GA.py /app/GA.py
WORKDIR /app
# CMD [ "python3", "-u", "./Evol_Ctr.py" ]
CMD ["gunicorn", "-b",  "0.0.0.0:6004", "Evol_Ctr:app"]