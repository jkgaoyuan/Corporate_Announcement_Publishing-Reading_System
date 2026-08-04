import request from './request.js';

export const getAuditLogs = (params) => request.get('/audit-logs', { params });
