import request from './request.js';

export const listComments = (announcementId) =>
  request.get(`/announcements/${announcementId}/comments`);

export const createComment = (announcementId, data) =>
  request.post(`/announcements/${announcementId}/comments`, data);

export const deleteComment = (commentId) =>
  request.delete(`/comments/${commentId}`);
