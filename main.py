from neo4j import GraphDatabase

URI = "neo4j://127.0.0.1:7687"
AUTH = ("neo4j", "cbdelab6")



def main():
    print("1")
    driver = GraphDatabase.driver(URI, auth=AUTH)
    cypher = """
        MATCH (n) DETACH DELETE n
        """
    driver.session().run(cypher)
    print("2")
    cypher = """
    CREATE (r1:Region {r_regionkey: 1, r_name: 'EUROPE'})
    """
    driver.session().run(cypher)
    print("3")
    cypher = """
        MATCH (r:Region)
        RETURN r
        """
    print(driver.session().run(cypher).data())
    print("4")
    
    driver.close()

if __name__ == "__main__":
    main()