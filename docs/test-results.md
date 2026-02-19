#1 [internal] load local bake definitions
#1 reading from stdin 541B done
#1 DONE 0.0s

#2 [internal] load build definition from Dockerfile
#2 transferring dockerfile: 821B done
#2 DONE 0.0s

#3 [internal] load metadata for docker.io/library/python:3.9-slim
#3 DONE 0.3s

#4 [internal] load .dockerignore
#4 transferring context: 2B done
#4 DONE 0.0s

#5 [1/7] FROM docker.io/library/python:3.9-slim@sha256:2d97f6910b16bd338d3060f261f53f144965f755599aab1acda1e13cf1731b1b
#5 DONE 0.0s

#6 [internal] load build context
#6 transferring context: 8.23kB done
#6 DONE 0.0s

#7 [5/7] ADD --chmod=755 api/entrypoint.sh /usr/local/bin/
#7 CACHED

#8 [3/7] WORKDIR /api
#8 CACHED

#9 [2/7] RUN apt-get update && apt-get install -y     gcc     libpq-dev     python3-dev     build-essential     postgresql-client     && rm -rf /var/lib/apt/lists/*
#9 CACHED

#10 [4/7] COPY api/requirements.txt /tmp/requirements.txt
#10 CACHED

#11 [6/7] RUN pip install --no-cache-dir -r /tmp/requirements.txt
#11 CACHED

#12 [7/7] COPY api/ .
#12 DONE 0.0s

#13 exporting to image
#13 exporting layers 0.0s done
#13 writing image sha256:eb0aee1ddc45b5f1b3f50f40f14ac2d83651042764985a07e9b9fcc18a9ecad8 done
#13 naming to docker.io/library/parsnip-backend-api done
#13 DONE 0.0s

#14 resolving provenance for metadata file
#14 DONE 0.0s
Venv /home/christian/Projects/parsnip-backend/.venv-test is not writable; using /home/christian/Projects/parsnip-backend/.venv-test-local instead
Requirement already satisfied: pip in ./.venv-test-local/lib/python3.12/site-packages (26.0.1)
Requirement already satisfied: pytest==8.2.1 in ./.venv-test-local/lib/python3.12/site-packages (from -r test/requirements.txt (line 1)) (8.2.1)
Requirement already satisfied: requests==2.32.3 in ./.venv-test-local/lib/python3.12/site-packages (from -r test/requirements.txt (line 2)) (2.32.3)
Requirement already satisfied: psycopg2-binary==2.9.9 in ./.venv-test-local/lib/python3.12/site-packages (from -r test/requirements.txt (line 3)) (2.9.9)
Requirement already satisfied: iniconfig in ./.venv-test-local/lib/python3.12/site-packages (from pytest==8.2.1->-r test/requirements.txt (line 1)) (2.3.0)
Requirement already satisfied: packaging in ./.venv-test-local/lib/python3.12/site-packages (from pytest==8.2.1->-r test/requirements.txt (line 1)) (26.0)
Requirement already satisfied: pluggy<2.0,>=1.5 in ./.venv-test-local/lib/python3.12/site-packages (from pytest==8.2.1->-r test/requirements.txt (line 1)) (1.6.0)
Requirement already satisfied: charset-normalizer<4,>=2 in ./.venv-test-local/lib/python3.12/site-packages (from requests==2.32.3->-r test/requirements.txt (line 2)) (3.4.4)
Requirement already satisfied: idna<4,>=2.5 in ./.venv-test-local/lib/python3.12/site-packages (from requests==2.32.3->-r test/requirements.txt (line 2)) (3.11)
Requirement already satisfied: urllib3<3,>=1.21.1 in ./.venv-test-local/lib/python3.12/site-packages (from requests==2.32.3->-r test/requirements.txt (line 2)) (2.6.3)
Requirement already satisfied: certifi>=2017.4.17 in ./.venv-test-local/lib/python3.12/site-packages (from requests==2.32.3->-r test/requirements.txt (line 2)) (2026.1.4)
============================= test session starts ==============================
platform linux -- Python 3.12.3, pytest-8.2.1, pluggy-1.6.0
rootdir: /home/christian/Projects/parsnip-backend
collected 32 items

test/availability/test_bitfields_availability.py .                       [  3%]
test/availability/test_configurations_availability.py ..                 [  9%]
test/availability/test_enums_availability.py .                           [ 12%]
test/availability/test_export_availability.py .                          [ 15%]
test/availability/test_objects_availability.py .                         [ 18%]
test/availability/test_switches_availability.py .                        [ 21%]
test/bitfields/test_bitfields_endpoints.py ..                            [ 28%]
test/configuration_associations/test_configuration_associations.py .     [ 31%]
test/enums/test_enums_parser_scoped.py ...                               [ 40%]
test/enumvalues/test_enumvalues_endpoints.py ...                         [ 50%]
test/impacted/test_delete_impacts.py .....                               [ 65%]
test/parsers/test_parsers_endpoints.py ..                                [ 71%]
test/roundtrip/test_bitfields_roundtrip.py .                             [ 75%]
test/roundtrip/test_configurations_roundtrip.py .                        [ 78%]
test/roundtrip/test_enums_roundtrip.py .                                 [ 81%]
test/roundtrip/test_export_consistency.py .                              [ 84%]
test/roundtrip/test_objects_roundtrip.py .                               [ 87%]
test/roundtrip/test_switches_roundtrip.py .                              [ 90%]
test/schema/test_core_schema.py .                                        [ 93%]
test/test_docker_setup.py ..                                             [100%]

============================== 32 passed in 3.51s ==============================
