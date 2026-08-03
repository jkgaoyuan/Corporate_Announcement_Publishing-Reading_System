import request from './request.js';

export const markAsRead = (announcementId) => request.post(`/read-records/${announcementId}/read`);
