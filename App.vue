<script>
	export default {
		onLaunch: function() {
			console.log('App Launch')
			// 监听语言变化
			this.listenLanguageChange()
		},
		onShow: function() {
			console.log('App Show')
		},
		onHide: function() {
			console.log('App Hide')
		},
		methods: {
			listenLanguageChange() {
				uni.$on('languageChange', (lang) => {
					console.log('Language changed to:', lang)
					// 可以在这里添加全局语言变更的处理逻辑
				})
			}
		}
	}
</script> 
<style>
	/*每个页面公共css */
</style>
