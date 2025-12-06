import aiohttp
import ssl
import functools


def disable_ssl_verification():
    """禁用SSL验证"""
    # 保存原始函数
    original_create_default_context = ssl.create_default_context
    original_wrap_socket = ssl.wrap_socket
    
    # 创建一个禁用验证的上下文创建函数
    def create_insecure_context(*args, **kwargs):
        context = original_create_default_context(*args, **kwargs)
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        return context
    
    @functools.wraps(original_wrap_socket)
    def insecure_wrap_socket(sock, **kwargs):
        kwargs['cert_reqs'] = ssl.CERT_NONE
        kwargs['check_hostname'] = False
        return original_wrap_socket(sock, **kwargs)
    
    # 替换全局函数
    ssl.create_default_context = create_insecure_context
    ssl.wrap_socket = insecure_wrap_socket

    original_aiohttp_tcpconnector_init = aiohttp.TCPConnector.__init__
    @functools.wraps(original_aiohttp_tcpconnector_init)
    def patched_tcpconnector_init(self, *args, **kwargs):
        kwargs['ssl'] = False  # 完全禁用SSL验证
        return original_aiohttp_tcpconnector_init(self, *args, **kwargs)

    aiohttp.TCPConnector.__init__ = patched_tcpconnector_init
