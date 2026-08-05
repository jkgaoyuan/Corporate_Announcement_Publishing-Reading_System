import request from './request.js';

export const getAnnouncements = (params) => request.get('/announcements', { params });
export const getAnnouncement = (id) => request.get(`/announcements/${id}`);
export const createAnnouncement = (data) => request.post('/announcements', data);
export const updateAnnouncement = (id, data) => request.put(`/announcements/${id}`, data);
export const getLatestAnnouncements = (limit = 5) =>
  request.get('/announcements/latest', { params: { limit } });
export const getUnreadPopup = (limit = 5) =>
  request.get('/announcements/unread-popup', { params: { limit } });
