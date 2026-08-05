import request from './request.js';

export const markAsRead = (announcementId) => request.post(`/read-records/${announcementId}/read`);
export const getReadStats = (announcementId) => request.get(`/read-records/${announcementId}/stats`);
export const getUnreadUsers = (announcementId) => request.get(`/read-records/${announcementId}/unread-users`);
export const remindUnread = (announcementId) => request.post(`/read-records/${announcementId}/remind`);
