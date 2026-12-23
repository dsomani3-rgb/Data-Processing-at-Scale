# Base image: ubuntu:22.04
FROM ubuntu:22.04

# ARGs
# https://docs.docker.com/engine/reference/builder/#understand-how-arg-and-from-interact
ARG TARGETPLATFORM=linux/amd64,linux/arm64
ARG DEBIAN_FRONTEND=noninteractive

# neo4j 2025.08.0 installation (match GDS v2.21.0) and some cleanup
RUN apt-get update && \
    apt-get install -y wget gnupg software-properties-common && \
    wget -O - https://debian.neo4j.com/neotechnology.gpg.key | apt-key add - && \
    echo 'deb https://debian.neo4j.com stable latest' > /etc/apt/sources.list.d/neo4j.list && \
    add-apt-repository universe && \
    apt-get update && \
    apt-get install -y nano unzip neo4j=1:2025.08.0 python3-pip && \
    apt-get autoremove -y && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/* /tmp/* /var/tmp/*


# Working directory for the project
WORKDIR /cse511

# Install Java 21 and required utilities
RUN apt-get update && \
    apt-get install -y openjdk-21-jdk curl && \
    ln -s /usr/lib/jvm/java-21-openjdk-$(dpkg --print-architecture) /opt/java-home && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

ENV JAVA_HOME=/opt/java-home
ENV PATH="${JAVA_HOME}/bin:${PATH}"

# Install Python dependencies for loading the taxi dataset
RUN python3 -m pip install --no-cache-dir --upgrade pip && \
    python3 -m pip install --no-cache-dir neo4j pandas pyarrow

# Download March 2022 NYC Yellow Taxi dataset
RUN wget -O /cse511/yellow_tripdata_2022-03.parquet \
    https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2022-03.parquet

# Install Graph Data Science 2.21.0
RUN wget -O /var/lib/neo4j/plugins/neo4j-graph-data-science-2.21.0.jar \
    https://github.com/neo4j/graph-data-science/releases/download/2.21.0/neo4j-graph-data-science-2.21.0.jar

# Configure Neo4j networking and procedure permissions
RUN printf '\n\
server.default_listen_address=0.0.0.0\n\
server.http.listen_address=0.0.0.0:7474\n\
server.bolt.listen_address=0.0.0.0:7687\n\
dbms.security.procedures.allowlist=apoc.*,gds.*\n\
dbms.security.procedures.unrestricted=apoc.*,gds.*\n' \
    >> /etc/neo4j/neo4j.conf

# Initialize Neo4j credentials
RUN neo4j-admin dbms set-initial-password graphprocessing

# Copy the loader into the container
COPY ./data_loader.py /cse511/data_loader.py

# Run the data loader script
RUN chmod +x /cse511/data_loader.py && \
    neo4j start && \
    python3 data_loader.py && \
    neo4j stop

# Expose neo4j ports
EXPOSE 7474 7687

# Start neo4j service and show the logs on container run
CMD ["/bin/bash", "-c", "neo4j start && tail -f /dev/null"]
