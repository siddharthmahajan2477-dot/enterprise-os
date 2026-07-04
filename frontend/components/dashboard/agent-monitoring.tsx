import React, { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Bot,
  Play,
  PlayCircle,
  RefreshCw,
  Loader2,
  CheckCircle,
  AlertTriangle,
  Brain,
  Cpu,
  Flame,
  Check
} from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { getAgentsMonitoring, runAgent, runAllAgents } from "@/lib/api";

type AgentMonitoringProps = {
  token: string;
  companyId: number;
  currentUser: any;
  onPipelineRun?: () => void;
};

export function AgentMonitoring({ token, companyId, currentUser, onPipelineRun }: AgentMonitoringProps) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [agents, setAgents] = useState<any[]>([]);
  const [pipelineLogs, setPipelineLogs] = useState<any[]>([]);

  // Orchestrator actions states
  const [runningAll, setRunningAll] = useState(false);
  const [runningAgentId, setRunningAgentId] = useState<number | null>(null);

  const fetchAgents = async () => {
    setLoading(true);
    setError(null);
    try {
      const dashboard = await getAgentsMonitoring(token, companyId);
      setAgents(dashboard.agents || []);
      setPipelineLogs(dashboard.logs || []);
    } catch (err: any) {
      setError(err.message || "Failed to load agent pipeline telemetry.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAgents();
  }, [companyId]);

  const handleRunAll = async () => {
    setRunningAll(true);
    try {
      await runAllAgents(token, companyId, currentUser.user_id);
      alert("All corporate intelligence agents executed successfully!");
      await fetchAgents();
      if (onPipelineRun) {
        onPipelineRun();
      }
    } catch (err: any) {
      alert(err.message || "Pipeline execution failed.");
    } finally {
      setRunningAll(false);
    }
  };

  const handleRunAgent = async (agent: any) => {
    setRunningAgentId(agent.agent_id);
    try {
      await runAgent(token, {
        company_id: companyId,
        agent_name: agent.agent_name,
        trigger_type: "manual",
        triggered_by: currentUser.user_id
      });
      alert(`${agent.agent_name} scan executed successfully!`);
      await fetchAgents();
      if (onPipelineRun) {
        onPipelineRun();
      }
    } catch (err: any) {
      alert(err.message || "Agent execution failed.");
    } finally {
      setRunningAgentId(null);
    }
  };

  const getAgentStatusBadge = (status: string) => {
    const norm = status.toLowerCase();
    if (norm === "running" || norm === "active") return <Badge variant="success">running</Badge>;
    if (norm === "warning" || norm === "failed") return <Badge variant="danger">warning</Badge>;
    return <Badge variant="secondary">idle</Badge>;
  };

  if (loading) {
    return (
      <div className="flex h-96 flex-col items-center justify-center space-y-4">
        <Loader2 className="h-8 w-8 text-blue-500 animate-spin" />
        <p className="text-sm font-semibold text-slate-400 animate-pulse">Establishing secure telemetry handshake with AI agents...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header Panel */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-xl font-black text-slate-900">AI Agents Orchestrator</h2>
          <p className="text-xs text-slate-500 mt-1">
            Audit logs analyzer, threat detectors, and financial simulation runners.
          </p>
        </div>
        <div className="flex gap-2">
          <Button
            onClick={handleRunAll}
            disabled={runningAll}
            className="h-10 bg-gradient-to-r from-blue-600 to-violet-600 hover:from-blue-700 hover:to-violet-700 text-white font-bold"
          >
            {runningAll ? (
              <Loader2 className="h-4 w-4 animate-spin mr-1.5" />
            ) : (
              <Cpu className="h-4 w-4 mr-1.5" />
            )}
            Run All Agents Pipeline
          </Button>
          <Button onClick={fetchAgents} variant="outline" size="icon" className="h-10 w-10">
            <RefreshCw className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {/* Agents Grid */}
      <div className="grid gap-4 md:grid-cols-3">
        {agents.map((agent) => (
          <Card key={agent.agent_id} className="border border-slate-200 shadow-sm relative overflow-hidden flex flex-col justify-between">
            <CardHeader className="pb-3">
              <div className="flex justify-between items-start">
                <div className="rounded-lg bg-blue-50 p-2 text-blue-600">
                  <Bot className="h-5 w-5" />
                </div>
                {getAgentStatusBadge(agent.status)}
              </div>
              <CardTitle className="text-sm font-black mt-3">{agent.agent_name}</CardTitle>
              <CardDescription className="text-xs text-slate-500 min-h-[40px] mt-1 font-semibold leading-relaxed">
                {agent.description || "General analytical agent tracking corporate parameters."}
              </CardDescription>
            </CardHeader>
            <CardContent className="pt-0 space-y-4">
              {/* Telemetry info */}
              <div className="grid grid-cols-2 gap-2 text-[10px] font-bold uppercase tracking-wider text-slate-400 bg-slate-50 p-2.5 rounded-lg">
                <div>
                  <p>Tasks Executed</p>
                  <p className="text-slate-900 font-black mt-0.5 text-xs">{agent.tasks_processed || 0}</p>
                </div>
                <div>
                  <p>Warnings Raised</p>
                  <p className="text-slate-900 font-black mt-0.5 text-xs">{agent.alerts_generated || 0}</p>
                </div>
              </div>

              {/* Action Trigger Button */}
              <Button
                onClick={() => handleRunAgent(agent)}
                disabled={runningAgentId !== null || runningAll}
                variant="outline"
                className="w-full font-bold text-xs gap-1.5 h-9"
              >
                {runningAgentId === agent.agent_id ? (
                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                ) : (
                  <Play className="h-3.5 w-3.5" />
                )}
                Trigger Manual Analysis
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Agents Audits logs list */}
      <Card className="border border-slate-200 shadow-md">
        <CardHeader>
          <CardTitle className="text-sm font-black">Agent Pipeline Audit Logs</CardTitle>
          <CardDescription>Historical run parameters, actions executed, and anomaly triggers.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {pipelineLogs.length === 0 ? (
            <div className="p-6 border border-dashed text-center rounded-lg text-xs font-semibold text-slate-400">
              No pipeline audit logs registered. Run the agents to generate log entries.
            </div>
          ) : (
            pipelineLogs.slice(0, 10).map((log: any, idx: number) => (
              <div key={idx} className="flex items-start gap-3 rounded-lg border border-slate-100 bg-white p-3 shadow-sm text-xs">
                <div className="h-2 w-2 rounded-full bg-emerald-500 mt-1.5 shrink-0" />
                <div className="flex-1">
                  <div className="flex justify-between items-start gap-4">
                    <p className="font-bold text-slate-800">{log.action || "Agent Analysis Completed"}</p>
                    <span className="text-[10px] text-slate-400 font-bold uppercase">{new Date(log.timestamp || log.created_at).toLocaleTimeString()}</span>
                  </div>
                  {log.metadata_json && (
                    <p className="text-slate-500 font-semibold mt-1 leading-5">
                      {log.metadata_json}
                    </p>
                  )}
                </div>
              </div>
            ))
          )}
        </CardContent>
      </Card>
    </div>
  );
}
