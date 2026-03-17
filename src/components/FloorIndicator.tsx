import floorsData from "@/data/floors.json";

interface FloorIndicatorProps {
  currentFloor: string;
  destinationFloor: string;
}

const FloorIndicator = ({ currentFloor, destinationFloor }: FloorIndicatorProps) => {
  return (
    <div className="flex items-center justify-center gap-2">
      {floorsData.floors.map((floor, index) => {
        const isActive = floor.id === currentFloor;
        const isDestination = floor.id === destinationFloor;
        // Determine state for "progress" like logic?
        // Actually, just showing floors is simpler.
        // But let's make it look cleaner.

        return (
          <div key={floor.id} className="flex items-center">
            <div
              className={`w-10 h-10 rounded-full flex items-center justify-center text-sm font-medium transition-all duration-500 shadow-sm border-2 ${isActive
                  ? "bg-primary border-primary text-primary-foreground scale-110 z-10"
                  : isDestination && !isActive
                    ? "bg-transparent border-dashed border-primary text-primary"
                    : "bg-muted border-transparent text-muted-foreground"
                }`}
            >
              {floor.shortName}
            </div>
            {index < floorsData.floors.length - 1 && (
              <div
                className={`w-8 h-1 transition-colors duration-500 ${
                  // Logic to color the connector if moving through floors?
                  // For now, simpler is better.
                  "bg-muted"
                  }`}
              />
            )}
          </div>
        );
      })}
    </div>
  );
};

export default FloorIndicator;
