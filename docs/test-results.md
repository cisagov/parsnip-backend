#1 [internal] load local bake definitions
#1 reading from stdin 541B done
#1 DONE 0.0s

#2 [internal] load build definition from Dockerfile
#2 transferring dockerfile: 821B done
#2 DONE 0.0s

#3 [internal] load metadata for docker.io/library/python:3.9-slim
#3 DONE 0.1s

#4 [internal] load .dockerignore
#4 transferring context: 2B done
#4 DONE 0.0s

#5 [1/7] FROM docker.io/library/python:3.9-slim@sha256:2d97f6910b16bd338d3060f261f53f144965f755599aab1acda1e13cf1731b1b
#5 DONE 0.0s

#6 [internal] load build context
#6 transferring context: 76.83kB done
#6 DONE 0.0s

#7 [4/7] COPY api/requirements.txt /tmp/requirements.txt
#7 CACHED

#8 [2/7] RUN apt-get update && apt-get install -y     gcc     libpq-dev     python3-dev     build-essential     postgresql-client     && rm -rf /var/lib/apt/lists/*
#8 CACHED

#9 [3/7] WORKDIR /api
#9 CACHED

#10 [5/7] ADD --chmod=755 api/entrypoint.sh /usr/local/bin/
#10 CACHED

#11 [6/7] RUN pip install --no-cache-dir -r /tmp/requirements.txt
#11 CACHED

#12 [7/7] COPY api/ .
#12 DONE 0.0s

#13 exporting to image
#13 exporting layers 0.0s done
#13 writing image sha256:86ed3dc5dc6488f124272a4d8c8ff00fd02e7807bbe6a1fe00787bb44adef675 done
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
collected 42 items

test/availability/test_bitfields_availability.py .                       [  2%]
test/availability/test_configurations_availability.py ..                 [  7%]
test/availability/test_enums_availability.py .                           [  9%]
test/availability/test_export_availability.py .                          [ 11%]
test/availability/test_objects_availability.py .                         [ 14%]
test/availability/test_switches_availability.py .                        [ 16%]
test/bitfields/test_bitfields_endpoints.py ..                            [ 21%]
test/conditionals/test_conditionals_endpoints.py ..                      [ 26%]
test/configuration_associations/test_configuration_associations.py .     [ 28%]
test/enums/test_enums_parser_scoped.py ...                               [ 35%]
test/enumvalues/test_enumvalues_endpoints.py ...                         [ 42%]
test/impacted/test_delete_impacts.py ...........                         [ 69%]
test/objects/test_objects_endpoints.py ..                                [ 73%]
test/parsers/test_parsers_endpoints.py ..                                [ 78%]
test/roundtrip/test_bitfields_roundtrip.py .                             [ 80%]
test/roundtrip/test_configurations_roundtrip.py .                        [ 83%]
test/roundtrip/test_enums_roundtrip.py .                                 [ 85%]
test/roundtrip/test_export_consistency.py .                              [ 88%]
test/roundtrip/test_objects_roundtrip.py .                               [ 90%]
test/roundtrip/test_switches_roundtrip.py .                              [ 92%]
test/schema/test_core_schema.py .                                        [ 95%]
test/test_docker_setup.py ..                                             [100%]

============================== 42 passed in 4.10s ==============================
