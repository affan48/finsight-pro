'use client';

import React, { useEffect, useState, useMemo } from 'react';
import Header from '@/components/Header';
import AccountModal from '@/components/AccountModal';
import { AccountTypeBadge, StatusBadge, PostableBadge } from '@/components/Badge';
import { api } from '@/lib/api';
import { Account, AccountCreateInput, AccountTree, AccountType } from '@/types/finance';
import {
  Layers,
  Search,
  Plus,
  Filter,
  Edit2,
  Trash2,
  Sparkles,
  ChevronRight,
  ChevronDown,
  FolderTree,
  List,
  AlertCircle,
  CheckCircle2,
  RefreshCw,
  Folder,
  FileText,
  ToggleLeft,
  ToggleRight,
} from 'lucide-react';

export default function ChartOfAccountsPage() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [treeData, setTreeData] = useState<AccountTree[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  // Filters & Search
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedType, setSelectedType] = useState<string>('ALL');
  const [selectedStatus, setSelectedStatus] = useState<string>('ALL');
  const [selectedPostable, setSelectedPostable] = useState<string>('ALL');

  // View Mode: 'table' or 'tree'
  const [viewMode, setViewMode] = useState<'table' | 'tree'>('table');

  // Modal State
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingAccount, setEditingAccount] = useState<Account | null>(null);

  // Seed State
  const [seeding, setSeeding] = useState(false);

  // Expanded tree node tracker
  const [expandedNodes, setExpandedNodes] = useState<Record<string, boolean>>({});

  const loadAccounts = async () => {
    try {
      setLoading(true);
      setError(null);
      const [listRes, treeRes] = await Promise.all([
        api.getAccounts(),
        api.getAccountTree(),
      ]);
      setAccounts(listRes);
      setTreeData(treeRes);

      // Default expand top-level tree nodes
      const initialExpanded: Record<string, boolean> = {};
      treeRes.forEach((n) => {
        initialExpanded[n.id] = true;
      });
      setExpandedNodes(initialExpanded);
    } catch (err: any) {
      setError(err.message || 'Failed to load chart of accounts from API');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAccounts();
  }, []);

  const showNotification = (msg: string) => {
    setSuccessMessage(msg);
    setTimeout(() => {
      setSuccessMessage(null);
    }, 4500);
  };

  // Filter accounts
  const filteredAccounts = useMemo(() => {
    return accounts.filter((a) => {
      // Search
      if (searchQuery.trim()) {
        const query = searchQuery.toLowerCase().trim();
        const matchesCode = a.code.toLowerCase().includes(query);
        const matchesName = a.name.toLowerCase().includes(query);
        const matchesDesc = a.description?.toLowerCase().includes(query) || false;
        if (!matchesCode && !matchesName && !matchesDesc) return false;
      }

      // Type
      if (selectedType !== 'ALL' && a.type !== selectedType) {
        return false;
      }

      // Status
      if (selectedStatus === 'ACTIVE' && !a.is_active) return false;
      if (selectedStatus === 'INACTIVE' && a.is_active) return false;

      // Postable
      if (selectedPostable === 'POSTABLE' && !a.is_postable) return false;
      if (selectedPostable === 'HEADER' && a.is_postable) return false;

      return true;
    });
  }, [accounts, searchQuery, selectedType, selectedStatus, selectedPostable]);

  const handleSaveAccount = async (data: AccountCreateInput) => {
    if (editingAccount) {
      await api.updateAccount(editingAccount.id, data);
      showNotification(`Account ${data.code} updated successfully.`);
    } else {
      await api.createAccount(data);
      showNotification(`Account ${data.code} created successfully.`);
    }
    await loadAccounts();
  };

  const handleDeleteAccount = async (account: Account) => {
    const confirmMsg = `Are you sure you want to delete account ${account.code} - ${account.name}?`;
    if (!window.confirm(confirmMsg)) return;

    try {
      await api.deleteAccount(account.id);
      showNotification(`Account ${account.code} deleted successfully.`);
      await loadAccounts();
    } catch (err: any) {
      setError(err.message || 'Failed to delete account');
    }
  };

  const handleToggleStatus = async (account: Account) => {
    try {
      await api.updateAccount(account.id, {
        is_active: !account.is_active,
      });
      showNotification(
        `Account ${account.code} is now ${!account.is_active ? 'active' : 'inactive'}.`
      );
      await loadAccounts();
    } catch (err: any) {
      setError(err.message || 'Failed to update account status');
    }
  };

  const handleSeedDemo = async () => {
    setSeeding(true);
    try {
      const res = await api.seedDemoAccounts();
      showNotification(res.message);
      await loadAccounts();
    } catch (err: any) {
      setError(err.message || 'Failed to seed accounts');
    } finally {
      setSeeding(false);
    }
  };

  const toggleTreeNode = (nodeId: string) => {
    setExpandedNodes((prev) => ({
      ...prev,
      [nodeId]: !prev[nodeId],
    }));
  };

  // Recursive Tree Node Renderer
  const renderTreeNode = (node: AccountTree, depth = 0) => {
    const isExpanded = expandedNodes[node.id] ?? false;
    const hasChildren = node.children && node.children.length > 0;

    return (
      <div key={node.id} className="border-b border-[#E6EBF2]/60 last:border-b-0">
        <div
          className={`flex items-center justify-between py-2.5 px-4 hover:bg-slate-50 transition-colors ${
            !node.is_postable ? 'bg-slate-50/40 font-semibold text-[#172C4D]' : ''
          }`}
          style={{ paddingLeft: `${Math.max(16, depth * 28 + 16)}px` }}
        >
          <div className="flex items-center gap-2.5 min-w-0 flex-1">
            {hasChildren ? (
              <button
                onClick={() => toggleTreeNode(node.id)}
                className="p-1 hover:bg-slate-200 rounded text-slate-500 transition-colors"
              >
                {isExpanded ? (
                  <ChevronDown className="w-4 h-4" />
                ) : (
                  <ChevronRight className="w-4 h-4" />
                )}
              </button>
            ) : (
              <span className="w-6 inline-block" />
            )}

            {!node.is_postable ? (
              <Folder className="w-4 h-4 text-blue-600 shrink-0" />
            ) : (
              <FileText className="w-4 h-4 text-slate-400 shrink-0" />
            )}

            <span className="font-mono font-bold text-xs text-[#172C4D]">
              {node.code}
            </span>

            <span className="text-xs text-slate-800 truncate font-medium">
              {node.name}
            </span>

            {node.description && (
              <span className="text-[11px] text-slate-400 truncate hidden lg:inline max-w-xs">
                — {node.description}
              </span>
            )}
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <AccountTypeBadge type={node.type} />
            <PostableBadge isPostable={node.is_postable} />
            <StatusBadge isActive={node.is_active} />

            <div className="flex items-center gap-1 ml-2">
              <button
                onClick={() => {
                  setEditingAccount(node);
                  setIsModalOpen(true);
                }}
                className="p-1.5 rounded hover:bg-slate-100 text-slate-500 hover:text-[#172C4D] transition-colors"
                title="Edit Account"
              >
                <Edit2 className="w-3.5 h-3.5" />
              </button>
              <button
                onClick={() => handleDeleteAccount(node)}
                className="p-1.5 rounded hover:bg-rose-50 text-slate-400 hover:text-rose-600 transition-colors"
                title="Delete Account"
              >
                <Trash2 className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>

        {hasChildren && isExpanded && (
          <div>
            {node.children.map((child) => renderTreeNode(child, depth + 1))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="flex-1 flex flex-col bg-[#F6F8FC]">
      <Header
        title="Chart of Accounts"
        subtitle="General Ledger Account Taxonomy, Codes, and Hierarchy"
        actionButton={
          <div className="flex items-center gap-2.5">
            <button
              onClick={handleSeedDemo}
              disabled={seeding || loading}
              className="px-3.5 py-1.5 rounded-lg border border-[#E6EBF2] bg-white text-xs font-semibold text-slate-700 hover:bg-slate-50 flex items-center gap-1.5 shadow-sm transition-all"
            >
              <Sparkles className={`w-3.5 h-3.5 text-blue-600 ${seeding ? 'animate-spin' : ''}`} />
              <span>{seeding ? 'Seeding...' : 'Seed Standard Accounts'}</span>
            </button>
            <button
              onClick={() => {
                setEditingAccount(null);
                setIsModalOpen(true);
              }}
              className="px-4 py-1.5 rounded-lg bg-[#172C4D] text-white text-xs font-semibold hover:bg-[#11223C] flex items-center gap-1.5 shadow-sm transition-all"
            >
              <Plus className="w-3.5 h-3.5" />
              <span>Add Account</span>
            </button>
          </div>
        }
      />

      <main className="p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Success Banner */}
        {successMessage && (
          <div className="p-3.5 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-xs flex items-center gap-2.5 shadow-sm animate-fade-in">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span className="font-medium">{successMessage}</span>
          </div>
        )}

        {/* Error Banner */}
        {error && (
          <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 text-xs flex items-start gap-3 shadow-sm">
            <AlertCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
            <div className="flex-1">
              <span className="font-bold block">Error</span>
              <span>{error}</span>
            </div>
            <button
              onClick={() => setError(null)}
              className="text-xs font-semibold underline text-rose-700"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Toolbar: Category Tabs, Search & Filters, View Switcher */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] p-4 shadow-card space-y-4">
          {/* Category Tabs */}
          <div className="flex flex-wrap items-center gap-1.5 border-b border-[#E6EBF2] pb-3">
            {[
              { id: 'ALL', label: 'All Categories' },
              { id: 'ASSET', label: 'Assets (1000s)' },
              { id: 'LIABILITY', label: 'Liabilities (2000s)' },
              { id: 'EQUITY', label: 'Equity (3000s)' },
              { id: 'REVENUE', label: 'Revenue (4000s)' },
              { id: 'EXPENSE', label: 'Expenses (5000-6000s)' },
            ].map((tab) => (
              <button
                key={tab.id}
                onClick={() => setSelectedType(tab.id)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                  selectedType === tab.id
                    ? 'bg-[#172C4D] text-white shadow-sm'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          {/* Search Bar & Dropdowns & View Mode */}
          <div className="flex flex-col md:flex-row items-stretch md:items-center justify-between gap-3">
            {/* Search Input */}
            <div className="relative flex-1">
              <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                placeholder="Search by account code, name, or description..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-9 pr-4 py-2 text-xs rounded-lg border border-[#E6EBF2] focus:outline-none focus:border-[#172C4D] transition-colors"
              />
            </div>

            {/* Dropdown Filters */}
            <div className="flex flex-wrap items-center gap-2">
              <select
                value={selectedStatus}
                onChange={(e) => setSelectedStatus(e.target.value)}
                className="px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] bg-white text-slate-700 focus:outline-none focus:border-[#172C4D]"
              >
                <option value="ALL">All Statuses</option>
                <option value="ACTIVE">Active Only</option>
                <option value="INACTIVE">Inactive Only</option>
              </select>

              <select
                value={selectedPostable}
                onChange={(e) => setSelectedPostable(e.target.value)}
                className="px-3 py-2 text-xs rounded-lg border border-[#E6EBF2] bg-white text-slate-700 focus:outline-none focus:border-[#172C4D]"
              >
                <option value="ALL">All Levels</option>
                <option value="POSTABLE">Postable Accounts</option>
                <option value="HEADER">Header Groups</option>
              </select>

              {/* View Toggle */}
              <div className="flex items-center border border-[#E6EBF2] rounded-lg p-0.5 bg-slate-50">
                <button
                  onClick={() => setViewMode('table')}
                  className={`p-1.5 rounded-md text-xs font-semibold flex items-center gap-1 transition-all ${
                    viewMode === 'table'
                      ? 'bg-white shadow-sm text-[#172C4D]'
                      : 'text-slate-500 hover:text-slate-800'
                  }`}
                  title="Table View"
                >
                  <List className="w-4 h-4" />
                </button>
                <button
                  onClick={() => setViewMode('tree')}
                  className={`p-1.5 rounded-md text-xs font-semibold flex items-center gap-1 transition-all ${
                    viewMode === 'tree'
                      ? 'bg-white shadow-sm text-[#172C4D]'
                      : 'text-slate-500 hover:text-slate-800'
                  }`}
                  title="Hierarchical Tree View"
                >
                  <FolderTree className="w-4 h-4" />
                </button>
              </div>

              <button
                onClick={loadAccounts}
                className="p-2 border border-[#E6EBF2] rounded-lg text-slate-500 hover:bg-slate-50"
                title="Refresh from API"
              >
                <RefreshCw className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>

        {/* Content View: Table or Tree */}
        <div className="bg-white rounded-xl border border-[#E6EBF2] shadow-card overflow-hidden">
          {viewMode === 'table' ? (
            <div className="overflow-x-auto">
              <table className="w-full text-left border-collapse text-xs">
                <thead>
                  <tr className="border-b border-[#E6EBF2] text-[11px] font-semibold uppercase tracking-wider text-slate-500 bg-slate-50/70">
                    <th className="py-3 px-4">Code</th>
                    <th className="py-3 px-4">Account Name & Description</th>
                    <th className="py-3 px-4">Category</th>
                    <th className="py-3 px-4">Parent Group</th>
                    <th className="py-3 px-4">Posting Level</th>
                    <th className="py-3 px-4">Status</th>
                    <th className="py-3 px-4 text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#E6EBF2]">
                  {loading ? (
                    <tr>
                      <td colSpan={7} className="py-12 text-center text-slate-400">
                        Loading accounts from PostgreSQL database...
                      </td>
                    </tr>
                  ) : filteredAccounts.length > 0 ? (
                    filteredAccounts.map((acct) => (
                      <tr
                        key={acct.id}
                        className={`hover:bg-slate-50/80 transition-colors ${
                          !acct.is_postable ? 'bg-slate-50/30' : ''
                        }`}
                      >
                        <td className="py-3.5 px-4 font-mono font-bold text-[#172C4D]">
                          {acct.code}
                        </td>
                        <td className="py-3.5 px-4">
                          <div>
                            <span
                              className={`font-medium ${
                                !acct.is_postable ? 'font-bold text-[#172C4D]' : 'text-slate-800'
                              }`}
                            >
                              {acct.name}
                            </span>
                            {acct.description && (
                              <p className="text-[11px] text-slate-400 mt-0.5 line-clamp-1">
                                {acct.description}
                              </p>
                            )}
                          </div>
                        </td>
                        <td className="py-3.5 px-4">
                          <AccountTypeBadge type={acct.type} />
                        </td>
                        <td className="py-3.5 px-4 text-slate-600 font-mono text-[11px]">
                          {acct.parent_code ? (
                            <span>
                              {acct.parent_code} - {acct.parent_name}
                            </span>
                          ) : (
                            <span className="text-slate-400 italic">None (Root)</span>
                          )}
                        </td>
                        <td className="py-3.5 px-4">
                          <PostableBadge isPostable={acct.is_postable} />
                        </td>
                        <td className="py-3.5 px-4">
                          <StatusBadge isActive={acct.is_active} />
                        </td>
                        <td className="py-3.5 px-4 text-right">
                          <div className="flex items-center justify-end gap-1">
                            <button
                              onClick={() => handleToggleStatus(acct)}
                              className="p-1.5 rounded hover:bg-slate-100 text-slate-400 hover:text-slate-700"
                              title={acct.is_active ? 'Deactivate' : 'Activate'}
                            >
                              {acct.is_active ? (
                                <ToggleRight className="w-4 h-4 text-emerald-600" />
                              ) : (
                                <ToggleLeft className="w-4 h-4 text-slate-400" />
                              )}
                            </button>
                            <button
                              onClick={() => {
                                setEditingAccount(acct);
                                setIsModalOpen(true);
                              }}
                              className="p-1.5 rounded hover:bg-slate-100 text-slate-500 hover:text-[#172C4D]"
                              title="Edit Account"
                            >
                              <Edit2 className="w-3.5 h-3.5" />
                            </button>
                            <button
                              onClick={() => handleDeleteAccount(acct)}
                              className="p-1.5 rounded hover:bg-rose-50 text-slate-400 hover:text-rose-600"
                              title="Delete Account"
                            >
                              <Trash2 className="w-3.5 h-3.5" />
                            </button>
                          </div>
                        </td>
                      </tr>
                    ))
                  ) : (
                    <tr>
                      <td colSpan={7} className="py-12 text-center text-slate-400">
                        No accounts match your current filters. Try resetting the search or category filter.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          ) : (
            /* Hierarchical Tree View */
            <div className="p-2 divide-y divide-[#E6EBF2]">
              {treeData.length > 0 ? (
                treeData.map((node) => renderTreeNode(node))
              ) : (
                <div className="py-12 text-center text-slate-400 text-xs">
                  No account hierarchy found.
                </div>
              )}
            </div>
          )}

          {/* Table Footer */}
          <div className="px-5 py-3 border-t border-[#E6EBF2] bg-slate-50/50 flex items-center justify-between text-xs text-slate-500">
            <span>
              Showing {filteredAccounts.length} of {accounts.length} accounts
            </span>
            <span className="font-mono text-[11px]">
              GAAP Compliant Account Architecture
            </span>
          </div>
        </div>
      </main>

      {/* Account Modal for Create & Edit */}
      <AccountModal
        isOpen={isModalOpen}
        onClose={() => {
          setIsModalOpen(false);
          setEditingAccount(null);
        }}
        onSave={handleSaveAccount}
        initialAccount={editingAccount}
        availableParents={accounts}
      />
    </div>
  );
}

