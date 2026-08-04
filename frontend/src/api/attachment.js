import request from './request.js';

export const uploadAttachment = (announcementId, file) => {
  const formData = new FormData();
  formData.append('file', file);
  return request.post(`/announcements/${announcementId}/attachments`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
};

export const listAttachments = (announcementId) =>
  request.get(`/announcements/${announcementId}/attachments`);

export const downloadAttachment = (attachmentId) =>
  request.get(`/attachments/${attachmentId}/download`, { responseType: 'blob' });

export const deleteAttachment = (attachmentId) =>
  request.delete(`/attachments/${attachmentId}`);
