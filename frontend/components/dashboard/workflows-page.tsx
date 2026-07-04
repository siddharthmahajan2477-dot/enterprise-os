import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Route,
  Play,
  Plus,
  RefreshCw,
  Loader2,
  Settings,
  Activity,
  CheckCircle,
  HelpCircle,
  FileText,
  UserPlus
} from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { listWorkflows, createWorkflow, runWorkflowAutomation } from "@/lib/api";

type WorkflowsPageProps = {
  token: string;
  companyId: number;
  currentUser: any;
  onWorkflowExecute?: () => void;
};

export function WorkflowsPage({ token, companyId, currentUser, onWorkflowExecute }: WorkflowsPageProps) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [workflows, setWorkflows] = useState<any[]>([]);

  // Form states
  const [name, setName] = useState("");
  const [triggerEvent, setTriggerEvent] = useState("candidate_hired");
  const [steps, setSteps] = useState("");
  const [createLoading, setCreateLoading] = useState(false);

  // Sandbox states
  const [sandboxLoading, setSandboxLoading] = useState(false);
  const [sandboxResult, setSandboxResult] = useState<any>(null);

  const fetchWorkflows = async () => {
    setLoading(true);
    setError(null);
    try {
      const list = await listWorkflows(token, companyId);
      setWorkflows(list);
    } catch (err: any) {
      setError(err.message || "Failed to load active workflows.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchWorkflows();
  }, [companyId]);

  const handleCreateWorkflow = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;
    setCreateLoading(true);
    try {
      await createWorkflow(token, {
        company_id: companyId,
        name: name,
        trigger_event: triggerEvent,
        created_by: currentUser.user_id,
        steps: steps || "Create onboarding ticket"
      });
      setName("");
      setSteps("");
      alert("Workflow automation rule created successfully!");
      await fetchWorkflows();
    } catch (err: any) {
      alert(err.message || "Failed to create workflow.");
    } finally {
      setCreateLoading(false);
    }
  };

  const triggerSandbox = async (event: string, payload: any = {}) => {
    setSandboxLoading(true);
    setSandboxResult(null);
    try {
      const res = await runWorkflowAutomation(token, companyId, event, payload);
      setSandboxResult(res);
      if (onWorkflowExecute) {
        onWorkflowExecute();
      }
    } catch (err: any) {
      alert(err.message || "Simulation failed to execute.");
    } finally {
      setSandboxLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex h-96 flex-col items-center justify-center space-y-4">
        <Loader2 className="h-8 w-8 text-blue-500 animate-spin" />
        <p className="text-sm font-semibold text-slate-400 animate-pulse">Initializing trigger and rule engines...</p>
      </div>
    );
  }

  return (
    <div className="grid gap-5 xl:grid-cols-[1.1fr_0.9fr]">
      {/* Visual Workflows Builder & Creator */}
      <div className="space-y-5">
        <div className="flex justify-between items-center">
          <div>
            <h2 className="text-xl font-black text-slate-900">Workflow Automation Engine</h2>
            <p className="text-xs text-slate-500 mt-1">Design triggers, matching rules, and chained task executors.</p>
          </div>
          <Button onClick={fetchWorkflows} variant="outline" size="sm" className="h-9 gap-1.5 font-bold shadow-sm">
            <RefreshCw className="h-3.5 w-3.5" /> Refresh
          </Button>
        </div>

        {/* Existing workflows */}
        <Card className="border border-slate-200 shadow-md">
          <CardHeader>
            <CardTitle className="text-base font-black">Active Automation Chains</CardTitle>
            <CardDescription>Live rules managing company processes.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {workflows.length === 0 ? (
              <div className="p-8 border border-dashed text-center rounded-lg text-xs font-semibold text-slate-400">
                No active automation chains configured. Create one below to begin.
              </div>
            ) : (
              workflows.map((wf: any) => (
                <div key={wf.workflow_id} className="flex justify-between items-center border rounded-lg p-4 bg-white hover:border-blue-200 transition shadow-sm">
                  <div className="flex items-start gap-3">
                    <div className="rounded-lg bg-blue-50 p-2 text-blue-600">
                      <Route className="h-5 w-5" />
                    </div>
                    <div>
                      <p className="text-sm font-black text-slate-800">{wf.name}</p>
                      <div className="flex gap-2 items-center mt-1">
                        <Badge variant="secondary" className="text-[9px] px-1 bg-slate-50 uppercase tracking-wider font-bold">
                          Trigger: {wf.trigger_event}
                        </Badge>
                        <span className="text-[10px] text-slate-400 font-medium">Last Run: {wf.last_run ? new Date(wf.last_run).toLocaleTimeString() : "Never"}</span>
                      </div>
                    </div>
                  </div>
                  <Badge variant={wf.status === "active" ? "success" : "warning"}>
                    {wf.status}
                  </Badge>
                </div>
              ))
            )}
          </CardContent>
        </Card>

        {/* Create Workflow form */}
        <Card className="border border-slate-200 shadow-md">
          <CardHeader>
            <CardTitle className="text-base font-black">Add Custom Automation Chain</CardTitle>
            <CardDescription>Bind events directly to task templates and operations.</CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleCreateWorkflow} className="space-y-4">
              <div>
                <label className="text-xs font-bold text-slate-600">Rule Name</label>
                <Input
                  className="mt-1 h-10 border-slate-200"
                  placeholder="e.g. Employee Onboarding Automation"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label className="text-xs font-bold text-slate-600">Trigger Event</label>
                  <select
                    value={triggerEvent}
                    onChange={(e) => setTriggerEvent(e.target.value)}
                    className="mt-1 h-10 w-full rounded-lg border border-slate-200 bg-white px-3 text-xs font-semibold"
                  >
                    <option value="candidate_hired">Candidate Hired</option>
                    <option value="leave_approved">Leave Approved</option>
                    <option value="expense_spike">Expense Spike</option>
                    <option value="task_overdue">Task Overdue</option>
                  </select>
                </div>
                <div>
                  <label className="text-xs font-bold text-slate-600">Chained Action</label>
                  <Input
                    className="mt-1 h-10 border-slate-200"
                    placeholder="e.g. Create IT access ticket"
                    value={steps}
                    onChange={(e) => setSteps(e.target.value)}
                  />
                </div>
              </div>

              <Button type="submit" disabled={createLoading} className="w-full font-bold">
                {createLoading ? <Loader2 className="h-4 w-4 animate-spin mr-1.5" /> : <Plus className="h-4 w-4 mr-1.5" />}
                Add Automation Rule
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>

      {/* Trigger Testing Sandbox */}
      <div className="space-y-5">
        <Card className="border border-slate-200 shadow-md">
          <CardHeader>
            <CardTitle className="text-base font-black">Execution Testing Sandbox</CardTitle>
            <CardDescription>Manually trigger sandbox events and verify workflow outputs.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="rounded-lg border bg-slate-50 p-4 space-y-3">
              <p className="text-xs font-bold text-slate-600 uppercase tracking-wider">Candidate Hired Event</p>
              <p className="text-xs leading-4 text-slate-500 font-semibold">
                Simulates candidate selection. Fires rule engine to automatically build onboarding papers and IT setups.
              </p>
              <Button
                onClick={() => triggerSandbox("candidate_hired", { manager_id: currentUser.user_id, assignee_id: currentUser.user_id })}
                disabled={sandboxLoading}
                variant="outline"
                className="w-full font-bold text-xs gap-1.5 h-10 hover:bg-slate-100"
              >
                <UserPlus className="h-4 w-4" /> Trigger Candidate Hired Simulation
              </Button>
            </div>

            <div className="rounded-lg border bg-slate-50 p-4 space-y-3">
              <p className="text-xs font-bold text-slate-600 uppercase tracking-wider">Leave Approved Event</p>
              <p className="text-xs leading-4 text-slate-500 font-semibold">
                Simulates leave approvals, updating employee timesheet registry models instantly.
              </p>
              <Button
                onClick={() => triggerSandbox("leave_approved")}
                disabled={sandboxLoading}
                variant="outline"
                className="w-full font-bold text-xs gap-1.5 h-10 hover:bg-slate-100"
              >
                <Play className="h-4 w-4" /> Trigger Leave Approved Simulation
              </Button>
            </div>

            {/* Sandbox Execution results logs */}
            <AnimatePresence mode="wait">
              {sandboxResult && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  className="rounded-lg border border-emerald-200 bg-emerald-50/50 p-4"
                >
                  <div className="flex items-center gap-2 text-sm font-bold text-emerald-800">
                    <CheckCircle className="h-4 w-4 text-emerald-600" />
                    Execution Output Log
                  </div>
                  <div className="mt-3 text-xs leading-5 text-emerald-700 font-semibold space-y-1.5">
                    <p>• Trigger Event: <span className="font-black">{sandboxResult.trigger_event}</span></p>
                    <p>• Task Records Spawned: <span className="font-black">{sandboxResult.tasks_created?.length || 0}</span></p>
                    <p>• Rule Automations Evaluated: <span className="font-black">{sandboxResult.workflow_count || 0}</span></p>
                    <p className="text-[10px] text-emerald-600 font-bold uppercase mt-2">Chained actions completed successfully</p>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
