<template>
    <view class="page-wrapper">
        <view class="strip-page">
            <view class="title-bar">
                <button class="back-btn" @tap="goBack">‹</button>
                <text class="title">{{ $t('testAnalysis') }}</text>
                <view class="title-placeholder"></view>
            </view>

            <view class="content">s
                <view class="preview-card">
                    <image v-if="imageList" :src="imageList" class="preview-image" mode="aspectFit"></image>

                    <view v-else class="empty-preview">
                        <text class="empty-icon">🧪</text>
                        <text class="empty-title">{{ $t('stripImage') }}</text>
                        <text class="empty-text">{{ $t('stripImageHint') }}</text>
                    </view>
                </view>

                <view class="button-container">
                    <button class="btn" @click="getPho()">
                        {{ $t('selectImage') }}
                    </button>

                    <button class="btn camera-btn" @click="captureImage()">
                        {{ $t('capture') }}
                    </button>

                    <button class="btn primary-btn" @click="startProcess()">
                        {{ $t('startProcessing') }}
                    </button>

                    <button class="btn danger-btn" @click="delPho()">
                        {{ $t('cancel') }}
                    </button>
                </view>

                <view class="result" v-if="resultReady">
                    <view class="result-card">
                        <view class="result-header">
                            <text class="result-title">{{ $t('analysisIndicators') }}</text>
                            <text class="result-subtitle">{{ $t('tcRatio') }}</text>
                        </view>

                        <view class="metric-grid">
                            <view class="metric-item">
                                <text class="metric-label">Band_T</text>
                                <text class="metric-value">{{ bandT.toFixed(4) }}</text>
                            </view>

                            <view class="metric-item">
                                <text class="metric-label">Band_C</text>
                                <text class="metric-value">{{ bandC.toFixed(4) }}</text>
                            </view>

                            <view class="metric-item metric-main">
                                <text class="metric-label">{{ $t('tcRatio') }}</text>
                                <text class="metric-value main-value">{{ tcRatio.toFixed(3) }}</text>
                            </view>
                        </view>
                    </view>

                    <view class="image-group">
                        <view class="image-item">
                            <text class="image-label">{{ $t('extractedReactionAreaText') }}</text>
                            <view class="result-image-wrap">
                                <image :src="processedImgBase64" class="result-image" mode="aspectFit"></image>
                            </view>
                        </view>

                        <view class="image-item">
                            <text class="image-label">{{ $t('detectedStrip') }}</text>
                            <view class="result-image-wrap">
                                <image :src="extractedRegionBase64" class="result-image strip-image" mode="aspectFit"></image>
                            </view>
                        </view>
                    </view>

                    <view class="tc-region-group plain-tc-group">
                        <view class="tc-region-item">
                            <text class="tc-region-label">{{ $t('extractedRegionT') }}</text>
                            <view class="tc-region-image-wrap">
                                <image
                                    v-if="extractedRegionTBase64"
                                    :src="extractedRegionTBase64"
                                    class="tc-region-image"
                                    mode="aspectFit"
                                ></image>
                                <text v-else class="tc-empty-text">No Image</text>
                            </view>
                        </view>

                        <view class="tc-region-item">
                            <text class="tc-region-label">{{ $t('extractedRegionC') }}</text>
                            <view class="tc-region-image-wrap">
                                <image
                                    v-if="extractedRegionCBase64"
                                    :src="extractedRegionCBase64"
                                    class="tc-region-image"
                                    mode="aspectFit"
                                ></image>
                                <text v-else class="tc-empty-text">No Image</text>
                            </view>
                        </view>
                    </view>
                </view>

                <view class="placeholder-result" v-else>
                    <text class="placeholder-title">{{ $t('analysisResults') }}</text>
                    <text class="placeholder-desc">{{ $t('resultPlaceholderText') }}</text>
                </view>
            </view>
        </view>
    </view>
</template>

<script>
	// Example IP addresses. Replace them with the actual backend and WiFi camera IP addresses during deployment.
const API_BASE_URL = 'http://192.168.1.100:5000';
const CAMERA_CAPTURE_URL = 'http://192.168.1.80/capture';

export default {
    data() {
        return {
            imageList: '',
            bandT: 0,
            bandC: 0,
            tcRatio: 0,
            concentration: 0,
            processedImgBase64: '',
            extractedRegionBase64: '',
            extractedRegionTBase64: '',
            extractedRegionCBase64: '',
            resultReady: false
        };
    },

    methods: {
        goBack() {
            const pages = getCurrentPages();

            if (pages.length > 1) {
                uni.navigateBack({
                    delta: 1
                });
            } else {
                uni.reLaunch({
                    url: '/pages/home/home'
                });
            }
        },

        getPho() {
            const that = this;

            uni.chooseImage({
                count: 1,
                sizeType: ['original'],
                sourceType: ['album'],
                success: function(res) {
                    that.imageList = res.tempFilePaths[0];
                    that.resetResult();
                },
                fail: function(err) {
                    console.error('choose image failed:', err);
                    that.showResultPopup(that.$t('selectImageFailed') || 'Image selection failed.');
                }
            });
        },

        captureImage() {
            uni.showLoading({
                title: this.$t('capturing') || 'Capturing'
            });
        
            uni.downloadFile({
                url: `${CAMERA_CAPTURE_URL}?t=${Date.now()}`,
                timeout: 10000,
                success: res => {
                    uni.hideLoading();
        
                    console.log('camera capture response:', res);
        
                    if (res.statusCode === 200 && res.tempFilePath) {
                        this.imageList = res.tempFilePath;
                        this.resetResult();
        
                        uni.showToast({
                            title: this.$t('captureSuccess') || 'Captured',
                            icon: 'success'
                        });
                    } else {
                        this.showResultPopup(this.$t('cameraCaptureFailed') || 'Camera image acquisition failed.');
                    }
                },
                fail: error => {
                    uni.hideLoading();
        
                    console.error('camera capture failed:', error);
                    this.showResultPopup(
                        `${this.$t('cameraCaptureFailed') || 'Camera image acquisition failed'}: ${error.errMsg || ''}`
                    );
                }
            });
        },

        resetResult() {
            this.resultReady = false;
            this.bandT = 0;
            this.bandC = 0;
            this.tcRatio = 0;
            this.concentration = 0;
            this.processedImgBase64 = '';
            this.extractedRegionBase64 = '';
            this.extractedRegionTBase64 = '';
            this.extractedRegionCBase64 = '';
        },

        delPho() {
            this.imageList = '';
            this.resetResult();
        },

        startProcess() {
            const that = this;

            if (this.imageList) {
                uni.showLoading({
                    title: this.$t('processing')
                });

                console.log('upload image path:', this.imageList);

                uni.uploadFile({
                    url: `${API_BASE_URL}/analyze_image`,
                    filePath: that.imageList,
                    name: 'image',
                    timeout: 15000,
                    success: uploadFileRes => {
                        uni.hideLoading();

                        console.log('upload response:', uploadFileRes);

                        try {
                            const resData = JSON.parse(uploadFileRes.data);

                            if (uploadFileRes.statusCode === 200) {
                                that.bandT = Number(resData.Band_T) || 0;
                                that.bandC = Number(resData.Band_C) || 0;
                                that.tcRatio = Number(resData.TC_gray_ratio) || 0;
                                that.concentration = Number(resData.Concentration_ng_per_mL) || 0;

                                that.processedImgBase64 = resData.processed_img_base64
                                    ? 'data:image/png;base64,' + resData.processed_img_base64
                                    : '';

                                that.extractedRegionBase64 = resData.extracted_region_base64
                                    ? 'data:image/png;base64,' + resData.extracted_region_base64
                                    : '';

                                that.extractedRegionTBase64 = resData.extracted_region_T_base64
                                    ? 'data:image/png;base64,' + resData.extracted_region_T_base64
                                    : '';

                                that.extractedRegionCBase64 = resData.extracted_region_C_base64
                                    ? 'data:image/png;base64,' + resData.extracted_region_C_base64
                                    : '';

                                that.resultReady = true;
                            } else {
                                console.error('server status code:', uploadFileRes.statusCode);
                                console.error('server error:', uploadFileRes.data);
                                that.showResultPopup(`${this.$t('processingFailed')}: ${uploadFileRes.data}`);
                            }
                        } catch (e) {
                            console.error('response parse failed:', e);
                            that.showResultPopup(this.$t('serverResponseError'));
                        }
                    },
                    fail: error => {
                        uni.hideLoading();

                        console.error('request failed:', error);
                        that.showResultPopup(`${this.$t('uploadFailed')}: ${error.errMsg}`);
                    }
                });
            } else {
                this.showResultPopup(this.$t('pleaseSelectImage'));
            }
        },

        showResultPopup(msg) {
            uni.showModal({
                title: this.$t('prompt'),
                content: msg,
                showCancel: false,
                confirmText: this.$t('ok')
            });
        }
    }
};
</script>

<style>
page {
    width: 100%;
    height: 100%;
    background: #eef2f7;
    overflow: hidden;
}

button {
    margin: 0;
    padding: 0;
    line-height: 1.2;
    border-radius: 0;
    background: transparent;
}

button::after {
    border: none;
}

.page-wrapper {
    box-sizing: border-box;
    width: 100%;
    height: 100vh;
    background: #eef2f7;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}

.strip-page {
    position: relative;
    box-sizing: border-box;
    width: 390px;
    height: 844px;
    max-width: 100vw;
    max-height: 100vh;
    padding: 12px 12px 14px;
    padding-top: calc(12px + env(safe-area-inset-top));
    padding-bottom: calc(14px + env(safe-area-inset-bottom));
    background: linear-gradient(135deg, #d0e3ff, #f6fbff);
    color: #333333;
    overflow: hidden;
    box-shadow: 0 0 24px rgba(15, 23, 42, 0.12);
}

.title-bar {
    box-sizing: border-box;
    width: 100%;
    height: 34px;
    margin-bottom: 10px;
    display: grid;
    grid-template-columns: 34px minmax(0, 1fr) 34px;
    align-items: center;
}

.back-btn {
    box-sizing: border-box;
    width: 30px;
    height: 30px;
    border-radius: 9px;
    background: rgba(255, 255, 255, 0.72);
    border: 1px solid rgba(208, 227, 255, 0.95);
    color: #0066cc;
    font-size: 28px;
    line-height: 26px;
    font-weight: 400;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 7px rgba(0, 100, 200, 0.12);
}

.back-btn:active {
    transform: scale(0.96);
}

.title {
    display: block;
    text-align: center;
    font-size: 20px;
    line-height: 34px;
    font-weight: 700;
    color: #2f3a4a;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.title-placeholder {
    width: 34px;
    height: 34px;
}

.content {
    box-sizing: border-box;
    width: 100%;
    height: calc(100% - 44px);
    padding: 12px;
    border: 1.5px solid #ffcc80;
    border-radius: 14px;
    background: linear-gradient(135deg, #ffffff, #f3ecff);
    box-shadow: 0 4px 14px rgba(0, 100, 200, 0.13);
    overflow-y: auto;
    overflow-x: hidden;
}

.preview-card {
    box-sizing: border-box;
    width: 100%;
    height: 204px;
    border: 1.5px solid #ffcc80;
    border-radius: 12px;
    background: #ffffff;
    box-shadow: 0 2px 8px rgba(0, 100, 200, 0.12);
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
}

.preview-image {
    width: 100%;
    height: 100%;
    background: #ffffff;
}

.empty-preview {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6px;
    color: #667085;
}

.empty-icon {
    font-size: 34px;
    line-height: 1;
}

.empty-title {
    font-size: 15px;
    line-height: 1.35;
    font-weight: 600;
    color: #2f3a4a;
}

.empty-text {
    font-size: 12px;
    line-height: 1.45;
    color: #667085;
    text-align: center;
}

.button-container {
    box-sizing: border-box;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
    margin-top: 10px;
    margin-bottom: 10px;
}

.btn {
    box-sizing: border-box;
    width: 100%;
    height: 38px;
    padding: 0 8px;
    border-radius: 10px;
    background: #e8f4ff;
    color: #0066cc;
    border: 1px solid #d0e3ff;
    font-size: 13px;
    font-weight: 600;
    line-height: 1.2;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    box-shadow: 0 2px 7px rgba(0, 100, 200, 0.12);
}

.camera-btn {
    background: #eef6ff;
    color: #0066cc;
    border-color: #b8d1ff;
}

.primary-btn {
    background: #0066cc;
    color: #ffffff;
    border-color: #0066cc;
}

.danger-btn {
    background: #fff1f0;
    color: #d92d20;
    border-color: #ffccc7;
}

.btn:active {
    transform: scale(0.98);
}

.result {
    box-sizing: border-box;
    width: 100%;
}

.result-card {
    box-sizing: border-box;
    width: 100%;
    border: 1px solid #d0e3ff;
    border-radius: 12px;
    overflow: hidden;
    background: #ffffff;
    margin-bottom: 10px;
    box-shadow: 0 1px 4px rgba(0, 100, 200, 0.08);
}

.result-header {
    box-sizing: border-box;
    width: 100%;
    height: 38px;
    padding: 8px 10px;
    background: #e8f4ff;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.result-title {
    font-size: 14px;
    line-height: 1.35;
    font-weight: 700;
    color: #2f3a4a;
}

.result-subtitle {
    font-size: 11px;
    line-height: 1.35;
    color: #667085;
}

.metric-grid {
    box-sizing: border-box;
    width: 100%;
    padding: 8px;
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
}

.metric-item {
    box-sizing: border-box;
    min-height: 56px;
    padding: 8px 6px;
    border-radius: 10px;
    background: rgba(248, 251, 255, 0.95);
    border: 1px solid rgba(208, 227, 255, 0.9);
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    gap: 4px;
}

.metric-main {
    background: rgba(0, 102, 204, 0.08);
    border-color: rgba(0, 102, 204, 0.24);
}

.metric-label {
    font-size: 11px;
    line-height: 1.25;
    color: #667085;
}

.metric-value {
    font-size: 13px;
    line-height: 1.25;
    font-weight: 700;
    color: #2f3a4a;
}

.main-value {
    font-size: 16px;
    color: #0066cc;
}

.image-group {
    box-sizing: border-box;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
    margin-bottom: 10px;
}

.image-item {
    box-sizing: border-box;
    min-height: 212px;
    padding: 7px;
    border-radius: 10px;
    background: #ffffff;
    border: 1px solid #d0e3ff;
    box-shadow: 0 1px 4px rgba(0, 100, 200, 0.08);
    display: flex;
    flex-direction: column;
    align-items: center;
}

.image-label {
    display: block;
    width: 100%;
    min-height: auto;
    font-size: 11px;
    line-height: 1.2;
    font-weight: 600;
    color: #2f3a4a;
    text-align: center;
    margin-bottom: 3px;
}

.result-image-wrap {
    width: 100%;
    height: 176px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.result-image,
.strip-image {
    width: 100%;
    height: 176px;
    border: 1.5px solid #ffcc80;
    border-radius: 8px;
    background: #ffffff;
    box-shadow: 0 1px 3px rgba(0, 100, 200, 0.08);
}

.tc-region-group {
    box-sizing: border-box;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
}

.plain-tc-group {
    margin-bottom: 10px;
}

.tc-region-item {
    box-sizing: border-box;
    min-height: 124px;
    padding: 6px;
    border-radius: 10px;
    background: #ffffff;
    border: 1px solid #d0e3ff;
    box-shadow: 0 1px 4px rgba(0, 100, 200, 0.08);
    display: flex;
    flex-direction: column;
    align-items: center;
}

.tc-region-label {
    display: block;
    width: 100%;
    min-height: auto;
    font-size: 10.5px;
    line-height: 1.15;
    font-weight: 600;
    color: #2f3a4a;
    text-align: center;
    margin-bottom: 3px;
}

.tc-region-image-wrap {
    box-sizing: border-box;
    width: 100%;
    height: 100px;
    border-radius: 8px;
    border: 1.5px solid #ffcc80;
    background: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}

.tc-region-image {
    width: 100%;
    height: 100%;
    background: #ffffff;
}

.tc-empty-text {
    font-size: 11px;
    color: #98a2b3;
}

.placeholder-result {
    box-sizing: border-box;
    width: 100%;
    min-height: 258px;
    margin-top: 10px;
    padding: 16px;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.72);
    border: 1px dashed #b8d1ff;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6px;
}

.placeholder-title {
    font-size: 15px;
    line-height: 1.35;
    font-weight: 600;
    color: #2f3a4a;
}

.placeholder-desc {
    font-size: 12px;
    line-height: 1.45;
    color: #667085;
    text-align: center;
}

@media screen and (max-width: 430px) {
    .page-wrapper {
        align-items: stretch;
        justify-content: stretch;
    }

    .strip-page {
        width: 100vw;
        height: 100vh;
        max-width: none;
        max-height: none;
        box-shadow: none;
    }
}

@media screen and (max-width: 360px) {
    .strip-page {
        padding-left: 10px;
        padding-right: 10px;
    }

    .title {
        font-size: 18px;
    }

    .content {
        padding: 10px;
    }

    .preview-card {
        height: 188px;
    }

    .btn {
        height: 36px;
        font-size: 12px;
        padding: 0 6px;
    }

    .metric-grid {
        gap: 6px;
    }

    .metric-value {
        font-size: 12px;
    }

    .main-value {
        font-size: 15px;
    }

    .image-item {
        min-height: 198px;
        padding: 7px;
    }

    .result-image-wrap,
    .result-image,
    .strip-image {
        height: 156px;
    }

    .image-label {
        font-size: 10px;
    }

    .tc-region-item {
        min-height: 116px;
        padding: 5px;
    }

    .tc-region-image-wrap {
        height: 96px;
    }

    .tc-region-label {
        min-height: auto;
        font-size: 10px;
        line-height: 1.15;
        margin-bottom: 3px;
    }

    .placeholder-result {
        min-height: 238px;
    }
}
</style>