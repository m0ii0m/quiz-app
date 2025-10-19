import { createRouter, createWebHistory } from 'vue-router';
import HomePage from '../views/HomePage.vue';
import NewQuizPage from '../views/NewQuizPage.vue';
import QuestionsManager from '../views/QuestionsManager.vue';
import EndQuizPage from '@/views/EndQuizPage.vue';
import AdminPage from '@/views/admin/AdminPage.vue';
import LoginPage from '@/views/admin/LoginPage.vue';
import QuestionsList from '@/views/admin/QuetionsList.vue';
const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'HomePage',
      component: HomePage,
    },
    {
      path: '/new-quiz',
      name: 'NewQuiz',
      component: NewQuizPage,
    },
    {
      path: '/questions',
      name: 'Questions',
      component: QuestionsManager,
    },
    {
      path: '/end-quiz',
      name: 'EndQuiz',
      component: EndQuizPage,
    },
    {
      path: '/admin',
      name: 'Admin',
      component: AdminPage,
    },
    {
      path: '/admin/login',
      name: 'Login',
      component: LoginPage,
    },
    {
      path: '/admin/questions',
      name: 'AdminQuestions',
      component: QuestionsList,
    },
    {
      path: '/about',
      name: 'About',
      // route level code-splitting
      // this generates a separate chunk (About.[hash].js) for this route
      // which is lazy-loaded when the route is visited.
      component: () => import('../views/AboutView.vue'),
    },
  ],
});

export default router;
