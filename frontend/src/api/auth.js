import request from './request.js';

export const login = (data) => request.post('/auth/login', data);
export const getCurrentUser = () => request.get('/users/me');
export const logout = () => request.post('/auth/logout');
