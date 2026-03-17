-- SNJB College Indoor Navigation - Database Schema
-- Standardizing the building graph representation

CREATE TABLE IF NOT EXISTS nodes (
    id VARCHAR(100) PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    floor VARCHAR(50) NOT NULL,
    type VARCHAR(50) NOT NULL, -- entrance, corridor, junction, stair, lift, classroom, lab, office
    svg_id VARCHAR(100) NOT NULL,
    department VARCHAR(100) DEFAULT 'common'
);

CREATE TABLE IF NOT EXISTS edges (
    id SERIAL PRIMARY KEY,
    from_node VARCHAR(100) REFERENCES nodes(id),
    to_node VARCHAR(100) REFERENCES nodes(id),
    weight FLOAT DEFAULT 1.0,
    CONSTRAINT unique_edge UNIQUE (from_node, to_node)
);

-- Indexing for fast lookups
CREATE INDEX IF NOT EXISTS idx_nodes_floor ON nodes(floor);
CREATE INDEX IF NOT EXISTS idx_nodes_type ON nodes(type);
CREATE INDEX IF NOT EXISTS idx_edges_from ON edges(from_node);
CREATE INDEX IF NOT EXISTS idx_edges_to ON edges(to_node);
