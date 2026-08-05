import request from './request.js';

export const listComments = (announcementId) =>
  request.get(`/announcements/${announcementId}/comments`);

export const createComment = (announcementId, data) =>
  request.post(`/announcements/${announcementId}/comments`, data);

export const deleteComment = (commentId) =>
  request.delete(`/comments/${commentId}`);

export const likeComment = (commentId) =>
  request.post(`/comments/${commentId}/like`);

export const unlikeComment = (commentId) =>
  request.delete(`/comments/${commentId}/like`);
