const urlParams = new URLSearchParams(window.location.search);
const isDebug = urlParams.get('debug') === '1';

const DebugService = {
  log(...args) {
    if (isDebug) {
      console.log(...args);
    }
  },
  error(...args) {
    if (isDebug) {
      console.error(...args);
    }
  },
};

export default DebugService;
