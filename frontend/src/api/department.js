import request from './request.js';

export const getDepartments = () => request.get('/departments');
