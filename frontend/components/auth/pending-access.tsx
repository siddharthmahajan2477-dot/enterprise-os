"use client";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

type JoinRequest = {
  company: string;
  companyCode: string;
  desiredRole: string;
  department: string;
  reason: string;
  reportingManager: string;
  permissions: string[];
};

function getRoleCode(role: string) {
  return role
    .split(" ")
    .filter(Boolean)
    .map((part) => part[0])
    .join("")
    .slice(0, 3)
    .toUpperCase();
}

export function PendingAccess({
  joinRequest,
  setPage
}: {
  joinRequest: JoinRequest;
  setPage: (page: any) => void;
}) {
  const employeeId = `${joinRequest.companyCode}${getRoleCode(joinRequest.desiredRole)}000021`;
  return (
    <div className="grid gap-5 xl:grid-cols-[0.9fr_1.1fr]">
      <Card className="glass-panel">
        <CardHeader>
          <Badge className="w-fit" variant="warning">Pending HR Approval</Badge>
          <CardTitle>Limited access only</CardTitle>
          <CardDescription>Your company workspace unlocks after HR approves role, department, manager, and permissions.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {[
            ["Company", joinRequest.company],
            ["Requested role", joinRequest.desiredRole],
            ["Department", joinRequest.department],
            ["Generated employee ID", employeeId],
            ["Reporting manager", "Waiting for HR assignment"]
          ].map(([label, value]) => (
            <div key={label} className="rounded-lg border border-slate-200 bg-white p-4">
              <p className="text-xs font-bold uppercase tracking-[0.12em] text-slate-400">{label}</p>
              <p className="mt-1 font-black">{value}</p>
            </div>
          ))}
        </CardContent>
      </Card>
      <Card className="glass-panel">
        <CardHeader>
          <CardTitle>Approval checklist</CardTitle>
          <CardDescription>Before approval, the task system, finance controls, dashboards, and sidebar remain restricted.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {["HR reviews employee details", "HR confirms requested role", "HR assigns department", "HR defines reporting manager", "HR sets permissions", "Workspace unlocks"].map((step, index) => (
            <div key={step} className="flex items-center gap-3 rounded-lg border border-slate-200 bg-white p-4">
              <div className={cn("flex h-8 w-8 items-center justify-center rounded-lg text-sm font-black", index < 2 ? "bg-blue-50 text-blue-700" : "bg-slate-100 text-slate-500")}>{index + 1}</div>
              <p className="font-semibold">{step}</p>
            </div>
          ))}
          <Button onClick={() => setPage("hr")} variant="outline" className="w-full">
            Open HR Approval Demo
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
