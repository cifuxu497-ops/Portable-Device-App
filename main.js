import App from './App'
import i18n from './utils/i18n'

// #ifndef VUE3
import Vue from 'vue'
import './uni.promisify.adaptor'
Vue.config.productionTip = false
App.mpType = 'app'

// 注册i18n到Vue原型
Vue.prototype.$t = i18n.t

const app = new Vue({
  ...App
})
app.$mount()
// #endif

// #ifdef VUE3
import { createSSRApp } from 'vue'
export function createApp() {
  const app = createSSRApp(App)
  
  // 注册i18n到全局属性
  app.config.globalProperties.$t = i18n.t
  
  return {
    app
  }
}
// #endif