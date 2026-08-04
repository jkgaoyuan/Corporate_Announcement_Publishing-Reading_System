import request from './request.js';

export const getDashboard = () => request.get('/statistics/dashboard');
