
import edgesData from '../data/edges.json';
import nodesData from '../data/nodes.json';
import roomsData from '../data/rooms.json';

interface Node {
    id: string;
    name: string;
    floor: string;
    type: string;
    svg_id: string;
    department?: string;
    neighbors: { [key: string]: number }; // Neighbor ID -> Weight
}

interface Step {
    id: string;
    instruction: string;
    focus: string;
    floor: string;
    landmark?: string;
}

class PathfindingEngine {
    nodes: Map<string, Node> = new Map();

    constructor() {
        this.loadGraph();
    }

    private loadGraph() {
        // 1. Load Nodes
        const allNodes = [...(nodesData.nodes || []), ...(roomsData.rooms || [])];

        allNodes.forEach((n: any) => {
            if (!this.nodes.has(n.id)) {
                this.nodes.set(n.id, {
                    id: n.id,
                    name: n.name,
                    floor: n.floor,
                    type: n.type,
                    svg_id: n.svg_id,
                    department: n.department_id || n.department || 'common',
                    neighbors: {}
                });
            }
        });

        // 2. Load Edges
        const edges = (edgesData as any).edges;
        edges.forEach((e: any) => {
            const u = e.from;
            const v = e.to;
            const w = e.weight;

            if (this.nodes.has(u) && this.nodes.has(v)) {
                this.nodes.get(u)!.neighbors[v] = w;
                this.nodes.get(v)!.neighbors[u] = w; // Undirected graph
            }
        });

        console.log(`[Frontend Graph] Loaded ${this.nodes.size} nodes and ${edges.length} edges.`);
    }

    public findPath(startId: string, endId: string): string[] | null {
        if (!this.nodes.has(startId) || !this.nodes.has(endId)) {
            console.error(`Missing start (${startId}) or end (${endId}) node.`);
            return null;
        }

        // Dijkstra's Algorithm
        const distances: Map<string, number> = new Map();
        const previous: Map<string, string | null> = new Map();
        const queue: Set<string> = new Set();

        this.nodes.forEach((_, id) => {
            distances.set(id, Infinity);
            previous.set(id, null);
            queue.add(id);
        });

        distances.set(startId, 0);

        while (queue.size > 0) {
            // Find node with min distance in queue
            let minNode: string | null = null;
            let minDist = Infinity;

            for (const id of queue) {
                const dist = distances.get(id)!;
                if (dist < minDist) {
                    minDist = dist;
                    minNode = id;
                }
            }

            if (minNode === null || minNode === endId) {
                break; // Target reached or unreachable
            }

            if (minDist === Infinity) {
                break; // Remaining nodes unreachable
            }

            queue.delete(minNode);

            const neighbors = this.nodes.get(minNode)!.neighbors;
            for (const neighborId in neighbors) {
                if (queue.has(neighborId)) {
                    const alt = minDist + neighbors[neighborId];
                    if (alt < distances.get(neighborId)!) {
                        distances.set(neighborId, alt);
                        previous.set(neighborId, minNode);
                    }
                }
            }
        }

        if (distances.get(endId) === Infinity) {
            return null; // No path
        }

        // Reconstruct path
        const path: string[] = [];
        let u: string | null = endId;
        while (u !== null) {
            path.unshift(u);
            u = previous.get(u)!;
        }

        return path;
    }

    public generateSteps(path: string[]): Step[] {
        const steps: Step[] = [];
        const floorLevels = { "basement": -1, "ground": 0, "first": 1, "second": 2, "third": 3 };

        path.forEach((nodeId, i) => {
            const node = this.nodes.get(nodeId);
            if (!node) return;

            let instruction = "";

            if (i === 0) {
                instruction = `Start at ${node.name}.`;
            } else if (i === path.length - 1) {
                instruction = `Arrive at your destination: ${node.name}.`;
            } else {
                const prevNodeId = path[i - 1];
                const prevNode = this.nodes.get(prevNodeId);

                if (prevNode && node.floor !== prevNode.floor) {
                    const currentLevel = floorLevels[node.floor as keyof typeof floorLevels] || 0;
                    const prevLevel = floorLevels[prevNode.floor as keyof typeof floorLevels] || 0;

                    const direction = currentLevel > prevLevel ? "Go up" : "Go down";
                    instruction = `${direction} to the ${node.floor} floor via ${node.name}.`;
                } else if (node.type === 'junction') {
                    instruction = `At the junction, proceed via ${node.name}.`;
                } else if (node.type === 'corridor') {
                    instruction = `Continue through ${node.name}.`;
                } else {
                    instruction = `Pass by ${node.name}.`;
                }
            }

            steps.push({
                id: `step-${i + 1}`,
                instruction: instruction,
                focus: node.svg_id,
                floor: node.floor,
                landmark: node.type !== 'corridor' && node.type !== 'junction' ? node.name : undefined
            });
        });

        // Optimize steps: Remove consecutive "Continue through" unless floor changes
        // For simplicity, keeping explicit steps but potentially could merge corridors.
        // Actually, let's keep it verbose for accuracy as per current backend.
        return steps;
    }
}

export const pathfinder = new PathfindingEngine();
