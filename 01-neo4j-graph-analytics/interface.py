from neo4j import GraphDatabase

class Interface:
    def __init__(self, uri, user, password):
        self._driver = GraphDatabase.driver(uri, auth=(user, password), encrypted=False)
        self._driver.verify_connectivity()

    def close(self):
        self._driver.close()


    def bfs(self, start_node, last_node):
        graph_name = "taxi_bfs"

        with self._driver.session() as session:
            # Remove any previous projection
            session.run("""
                CALL gds.graph.drop($name, false)
                YIELD graphName
                RETURN graphName
            """, name=graph_name).consume()

            # Project the directed taxi graph
            session.run("""
                CALL gds.graph.project(
                    $name,
                    'Location',
                    {
                        TRIP: {
                            orientation: 'NATURAL'
                        }
                    }
                )
                YIELD graphName
                RETURN graphName
            """, name=graph_name).consume()

            try:
                result = session.run("""
                    MATCH (source:Location {name: $start})
                    MATCH (target:Location {name: $last})
                    CALL gds.bfs.stream($graph, {
                        sourceNode: source,
                        targetNodes: [target]
                    })
                    YIELD path
                    RETURN [node IN nodes(path) |
                        {name: node.name}] AS path
                """, start=int(start_node),
                     last=int(last_node),
                     graph=graph_name)

                return [dict(record) for record in result]

            finally:
                session.run("""
                    CALL gds.graph.drop($name, false)
                    YIELD graphName
                    RETURN graphName
                """, name=graph_name).consume()

    def pagerank(self, max_iterations, weight_property):
        if weight_property not in ("distance", "fare"):
            raise ValueError("Unsupported weight property")

        graph_name = "taxi_pagerank"

        with self._driver.session() as session:
            session.run("""
                CALL gds.graph.drop($name, false)
                YIELD graphName
                RETURN graphName
            """, name=graph_name).consume()

            session.run("""
                CALL gds.graph.project(
                    $name,
                    'Location',
                    {
                        TRIP: {
                            orientation: 'NATURAL',
                            properties: [$weight]
                        }
                    }
                )
                YIELD graphName
                RETURN graphName
            """, name=graph_name,
                 weight=weight_property).consume()

            try:
                result = session.run("""
                    CALL gds.pageRank.stream($graph, {
                        maxIterations: $iterations,
                        dampingFactor: 0.85,
                        relationshipWeightProperty: $weight
                    })
                    YIELD nodeId, score
                    RETURN
                        gds.util.asNode(nodeId).name AS name,
                        score
                    ORDER BY score DESC, name ASC
                """, graph=graph_name,
                     iterations=int(max_iterations),
                     weight=weight_property)

                records = [dict(record) for record in result]

                if not records:
                    return []

                highest = records[0]
                lowest = min(
                    records,
                    key=lambda r: (r["score"], r["name"])
                )

                return [highest, lowest]

            finally:
                session.run("""
                    CALL gds.graph.drop($name, false)
                    YIELD graphName
                    RETURN graphName
                """, name=graph_name).consume()

