import allure
import pytest

from base.generateId import m_id, c_id
from base.apiutil import RequestBase
from common.readyaml import get_testcase_yaml


@allure.feature(next(m_id) + '用户登录（单接口）')
class TestLoginNegative:

    @allure.story(next(c_id) + "登录负向校验")
    @pytest.mark.parametrize('base_info,testcase', get_testcase_yaml('./testcase/Login/login_negative.yaml'))
    def test_login_negative(self, base_info, testcase):
        allure.dynamic.title(testcase['case_name'])
        RequestBase().specification_yaml(base_info, testcase)
