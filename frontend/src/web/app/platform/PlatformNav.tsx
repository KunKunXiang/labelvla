import { useEffect, useState } from 'react';
import { CircleHelp, Database, GitBranch, LayoutDashboard, ListTodo, ShieldCheck, Video } from 'lucide-react';
import { api } from './api';
import { usePage, type PlatformPage } from './usePage';

const MAIN_NAV: { key: Exclude<PlatformPage, null>; label: string; icon: typeof Database }[] = [
  { key: 'dashboard', label: '数据看板', icon: LayoutDashboard },
  { key: 'datasets', label: '数据管理', icon: Database },
  { key: 'tasks', label: '任务管理', icon: ListTodo },
];
const ANNOTATION_NAV = [
  { key: 'videos' as const, label: '视频库', icon: Video },
];
const SYSTEM_NAV: { key: Exclude<PlatformPage, null>; label: string; icon: typeof Database }[] = [
  { key: 'versions', label: '版本管理', icon: GitBranch },
  { key: 'qc', label: '质检管理', icon: ShieldCheck },
];

export function PlatformNav() {
  const [page, setPage] = usePage();
  const [taskCount, setTaskCount] = useState(0);
  useEffect(() => {
    let alive = true;
    api.taskStats().then((s) => { if (alive) setTaskCount(s.running); }).catch(() => { /* 未登录时忽略 */ });
    return () => { alive = false; };
  }, [page]);
  const renderLink = (item: { key: PlatformPage; label: string; icon: typeof Database }) => {
    const Icon = item.icon;
    const active = page === item.key || (item.key === 'datasets' && page === 'episodes') || (item.key === 'tasks' && (page === 'task-create' || page === 'task-detail'));
    return <button key={item.label} className={`g-nav-item ${active ? 'active' : ''}`} onClick={() => setPage(item.key)}><Icon /><span>{item.label}</span>{item.key === 'tasks' && taskCount > 0 && <small>{taskCount}</small>}</button>;
  };
  return <><header className="g-topbar"><strong className="g-platform-title">数据平台</strong><div className="g-user"><a className="g-help-link" href="/help/" title="打开使用指南"><CircleHelp /><span>帮助中心</span></a></div></header><aside className="g-sidebar"><nav><div className="g-nav-group">{MAIN_NAV.map(renderLink)}</div><div className="g-nav-group"><label>标注中心</label>{ANNOTATION_NAV.map(renderLink)}</div><div className="g-nav-group"><label>系统管理</label>{SYSTEM_NAV.map(renderLink)}</div></nav></aside></>;
}
