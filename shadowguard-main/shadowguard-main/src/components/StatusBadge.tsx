import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

type Status = "approved" | "pending" | "blocked";

interface StatusBadgeProps {
  status: Status;
  className?: string;
}

const statusConfig: Record<Status, { label: string; className: string }> = {
  approved: { label: "Approved", className: "bg-status-approved/10 text-status-approved border-status-approved/20" },
  pending: { label: "Pending", className: "bg-status-pending/10 text-status-pending border-status-pending/20" },
  blocked: { label: "Blocked", className: "bg-status-blocked/10 text-status-blocked border-status-blocked/20" },
};

export function StatusBadge({ status, className }: StatusBadgeProps) {
  const config = statusConfig[status];
  
  return (
    <Badge variant="outline" className={cn("font-medium", config.className, className)}>
      {config.label}
    </Badge>
  );
}
