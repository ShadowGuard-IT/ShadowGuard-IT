import { MetricCard } from "@/components/MetricCard";
import { RiskBadge } from "@/components/RiskBadge";
import { StatusBadge } from "@/components/StatusBadge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Shield, AlertTriangle, XCircle, CheckCircle } from "lucide-react";
import { LineChart, Line, PieChart, Pie, Cell, ResponsiveContainer, XAxis, YAxis, CartesianGrid, Tooltip } from "recharts";

const riskTrendData = [
  { date: "Mon", high: 12, medium: 23, low: 8 },
  { date: "Tue", high: 15, medium: 21, low: 10 },
  { date: "Wed", high: 18, medium: 25, low: 12 },
  { date: "Thu", high: 14, medium: 28, low: 15 },
  { date: "Fri", high: 20, medium: 30, low: 18 },
  { date: "Sat", high: 17, medium: 26, low: 14 },
  { date: "Sun", high: 22, medium: 32, low: 20 },
];

const statusDistribution = [
  { name: "Pending", value: 45, color: "hsl(var(--status-pending))" },
  { name: "Approved", value: 120, color: "hsl(var(--status-approved))" },
  { name: "Blocked", value: 28, color: "hsl(var(--status-blocked))" },
];

const recentDiscoveries = [
  { service: "Dropbox Business", domain: "dropbox.com", category: "File Sharing", risk: "high" as const, status: "pending" as const, discovered: "2 hours ago" },
  { service: "Slack", domain: "slack.com", category: "Communication", risk: "medium" as const, status: "approved" as const, discovered: "5 hours ago" },
  { service: "WhatsApp Web", domain: "web.whatsapp.com", category: "Messaging", risk: "high" as const, status: "blocked" as const, discovered: "8 hours ago" },
  { service: "Trello", domain: "trello.com", category: "Project Mgmt", risk: "low" as const, status: "approved" as const, discovered: "12 hours ago" },
  { service: "Discord", domain: "discord.com", category: "Communication", risk: "medium" as const, status: "pending" as const, discovered: "1 day ago" },
];

const Dashboard = () => {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
        <p className="text-muted-foreground mt-2">Real-time overview of Shadow IT detection and control</p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <MetricCard
          title="Total Services"
          value="193"
          trend={{ direction: "up", value: "+12%" }}
          icon={<Shield className="h-8 w-8" />}
        />
        <MetricCard
          title="High Risk Services"
          value="22"
          trend={{ direction: "up", value: "+5" }}
          icon={<AlertTriangle className="h-8 w-8" />}
        />
        <MetricCard
          title="Blocked Services"
          value="28"
          trend={{ direction: "neutral", value: "0" }}
          icon={<XCircle className="h-8 w-8" />}
        />
        <MetricCard
          title="Approved Services"
          value="120"
          trend={{ direction: "up", value: "+8" }}
          icon={<CheckCircle className="h-8 w-8" />}
        />
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Risk Trend (7 Days)</CardTitle>
            <CardDescription>Service discoveries by risk level</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={riskTrendData}>
                <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                <XAxis dataKey="date" stroke="hsl(var(--muted-foreground))" />
                <YAxis stroke="hsl(var(--muted-foreground))" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: "hsl(var(--card))",
                    border: "1px solid hsl(var(--border))",
                    borderRadius: "var(--radius)",
                  }}
                />
                <Line type="monotone" dataKey="high" stroke="hsl(var(--risk-high))" strokeWidth={2} />
                <Line type="monotone" dataKey="medium" stroke="hsl(var(--risk-medium))" strokeWidth={2} />
                <Line type="monotone" dataKey="low" stroke="hsl(var(--risk-low))" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Status Distribution</CardTitle>
            <CardDescription>Current service approval status</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={statusDistribution}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  outerRadius={100}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {statusDistribution.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{
                    backgroundColor: "hsl(var(--card))",
                    border: "1px solid hsl(var(--border))",
                    borderRadius: "var(--radius)",
                  }}
                />
              </PieChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Recent Discoveries</CardTitle>
          <CardDescription>Latest Shadow IT services detected across your organization</CardDescription>
        </CardHeader>
        <CardContent>
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead>Service</TableHead>
                <TableHead>Domain</TableHead>
                <TableHead>Category</TableHead>
                <TableHead>Risk Level</TableHead>
                <TableHead>Status</TableHead>
                <TableHead>Discovered</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {recentDiscoveries.map((item, index) => (
                <TableRow key={index}>
                  <TableCell className="font-medium">{item.service}</TableCell>
                  <TableCell className="text-muted-foreground">{item.domain}</TableCell>
                  <TableCell>{item.category}</TableCell>
                  <TableCell>
                    <RiskBadge level={item.risk} />
                  </TableCell>
                  <TableCell>
                    <StatusBadge status={item.status} />
                  </TableCell>
                  <TableCell className="text-muted-foreground">{item.discovered}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
};

export default Dashboard;
