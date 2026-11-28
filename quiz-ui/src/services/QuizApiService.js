import axios from 'axios';
import DebugService from './DebugService';

const instance = axios.create({
  baseURL: `${import.meta.env.VITE_API_URL}`,
  json: true,
});

export default {
  async call(method, resource, data = null, token = null) {
    var headers = {
      'Content-Type': 'application/json',
    };
    if (token != null) {
      headers.authorization = 'Bearer ' + token;
    }

    return instance({
      method,
      headers: headers,
      url: resource,
      data,
    })
      .then((response) => {
        return { status: response.status, data: response.data };
      })
      .catch((error) => {
        DebugService.error(error);
      });
  },
  getQuizInfo() {
    return this.call('get', '/quiz-info');
  },
  getQuestionById(id, token) {
    return this.call('get', `/questions/${id}`, null, token);
  },
  getQuestionByPosition(position) {
    return this.call('get', `/questions?position=${position}`);
  },
  postLogin(data) {
    return this.call('post', '/login', data);
  },
  postQuestions(data, token) {
    return this.call('post', '/questions', data, token);
  },
  postRebuildDB(data) {
    return this.call('post', '/rebuild-db', data);
  },
  postParticipation(data) {
    return this.call('post', '/participations', data);
  },
  deleteQuestionById(id, token) {
    return this.call('delete', `/questions/${id}`, null, token);
  },
  deleteAllQuestions() {
    return this.call('delete', '/questions/all');
  },
  deleteAllParticipations() {
    return this.call('delete', '/participations/all');
  },
  updateQuestionById(id, data, token) {
    return this.call('put', `/questions/${id}`, data, token);
  },
};
