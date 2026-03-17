import { Building2, FlaskConical, BookOpen, Briefcase } from "lucide-react";
import roomsData from "@/data/rooms.json";

interface Room {
  id: string;
  name: string;
  type: string;
  floor: string;
  department: string;
}

interface RoomListProps {
  searchQuery: string;
  selectedRoom: string | null;
  onSelectRoom: (roomId: string) => void;
}

const getIcon = (type: string) => {
  switch (type) {
    case "lab":
      return <FlaskConical className="h-4 w-4" />;
    case "classroom":
      return <BookOpen className="h-4 w-4" />;
    case "office":
      return <Briefcase className="h-4 w-4" />;
    default:
      return <Building2 className="h-4 w-4" />;
  }
};

const getFloorLabel = (floor: string) => {
  if (floor === "G") return "Ground";
  return `Floor ${floor}`;
};

const RoomList = ({ searchQuery, selectedRoom, onSelectRoom }: RoomListProps) => {
  const filteredRooms = roomsData.rooms.filter(
    (room) =>
      room.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      room.department.toLowerCase().includes(searchQuery.toLowerCase()) ||
      room.type.toLowerCase().includes(searchQuery.toLowerCase())
  );

  if (filteredRooms.length === 0) {
    return (
      <div className="text-center py-8 text-muted-foreground">
        <p>No rooms found matching "{searchQuery}"</p>
      </div>
    );
  }

  return (
    <div className="space-y-2 max-h-64 overflow-y-auto pr-1">
      {filteredRooms.map((room) => (
        <button
          key={room.id}
          onClick={() => onSelectRoom(room.id)}
          className={`w-full nav-card text-left p-4 cursor-pointer transition-all ${
            selectedRoom === room.id
              ? "border-primary bg-primary/5 shadow-md"
              : "hover:border-primary/30"
          }`}
        >
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-center gap-3">
              <div className="p-2 rounded-lg bg-secondary/50 text-primary">
                {getIcon(room.type)}
              </div>
              <div>
                <span className="font-medium text-sm block">{room.name}</span>
                <span className="text-xs text-muted-foreground">
                  {room.department}
                </span>
              </div>
            </div>
            <span className="floor-badge text-xs">{getFloorLabel(room.floor)}</span>
          </div>
        </button>
      ))}
    </div>
  );
};

export default RoomList;
