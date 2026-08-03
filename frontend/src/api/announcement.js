import request from './request.js';

export const getAnnouncements = (params) => request.get('/announcements', { params });
export const getAnnouncement = (id) => request.get(`/announcements/${id}`);
export const createAnnouncement = (data) => request.post('/announcements', data);
